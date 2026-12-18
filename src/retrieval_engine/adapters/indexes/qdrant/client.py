"""Translate domain records and scoped vector queries into Qdrant operations."""

from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING, Any, Self, cast

from qdrant_client import AsyncQdrantClient
from qdrant_client import models as m

from ....domain.documents.chunk import Chunk
from ....domain.embeddings.specification import (
    CompositeSpec,
    DenseVector,
    EmbeddingSpec,
    MultiVector,
    Vector,
)
from ....domain.retrieval.query import RetrievalQuery
from ....domain.retrieval.result import Hit
from ....domain.retrieval.scoring import metrics
from ....ports.storage.index import Record
from .schema import CollectionSchema

if TYPE_CHECKING:
    from retrieval_engine.config.indexes.qdrant import Qdrant


def passage(payload: dict[str, Any] | None) -> Chunk:
    """Reconstruct a passage from a point requested with its full payload."""
    if payload is None:
        raise ValueError("missing_payload")
    return Chunk(**payload)


def payload_vector(mode: str, v: Vector) -> DenseVector | MultiVector | m.SparseVector:
    """Convert sparse token maps into aligned Qdrant indices and weights."""
    if mode == "sparse":
        if not isinstance(v, dict):
            raise ValueError("invalid_sparse_vector")
        return m.SparseVector(indices=list(v), values=list(v.values()))
    return cast(DenseVector | MultiVector, v)


class QdrantIndex:
    """Implement persistent vector search and snapshot administration in Qdrant.

    The engine opens the configured alias once and shares the client across
    indexing, navigation and retrieval. The schema module defines named
    vectors. Administration owns collection creation and alias changes.
    """

    settings: CollectionSchema

    def __init__(self, client: AsyncQdrantClient, name: str) -> None:
        """Bind operations to the selected alias or staging collection."""
        self.client = client
        self.name = name

    @classmethod
    async def open(cls, s: Qdrant, spec: EmbeddingSpec | CompositeSpec) -> Self:
        """Open local or server storage and validate embedding compatibility.

        Raises:
            ValueError: If the existing schema fingerprint or alias is incompatible.
        """
        client = (
            AsyncQdrantClient(path=s.path)
            if s.path
            else AsyncQdrantClient(":memory:")
            if s.host == ":memory:"
            else AsyncQdrantClient(
                host=s.host,
                port=s.port,
                https=s.https,
                api_key=s.api_key.get_secret_value() if s.api_key else None,
            )
        )
        try:
            from .administration import ensure
            from .schema import schema

            index = cls(client, s.collection)
            index.settings = schema(spec)
            await ensure(client, s.collection, index.settings)
            return index
        except Exception:
            await client.close()
            raise

    async def fetch(self, keys: list[str]) -> list[Chunk]:
        """Fetch existing passages by their namespaced storage keys."""
        points = await self.client.retrieve(
            self.name, ids=keys, with_payload=True, with_vectors=False
        )
        return [passage(p.payload) for p in points]

    async def structure(self, sources: tuple[str, ...]) -> tuple[bool, bool]:
        """Report whether visible passages have ordering and heading metadata."""
        if not sources:
            return False, False
        scope = (
            []
            if "*" in sources
            else [
                m.FieldCondition(
                    key="source.connector", match=m.MatchAny(any=list(sources))
                )
            ]
        )

        async def exists(key: str) -> bool:
            """Probe one metadata field within the caller's visible sources."""
            rows, _ = await self.client.scroll(
                self.name,
                limit=1,
                with_payload=False,
                with_vectors=False,
                scroll_filter=m.Filter(
                    must=scope,
                    must_not=[
                        m.IsEmptyCondition(
                            is_empty=m.PayloadField(key="metadata." + key)
                        )
                    ],
                ),
            )
            return bool(rows)

        return await exists("chunk_index"), await exists("header_hierarchy")

    async def scan(self) -> list[Chunk]:
        """Scroll through all stored payloads without loading vectors."""
        out: list[Chunk] = []
        offset = None
        while True:
            points, offset = await self.client.scroll(
                self.name, offset=offset, limit=256, with_vectors=False
            )
            out.extend(passage(p.payload) for p in points)
            if offset is None:
                return out

    async def write(self, records: list[Record], remove: set[str]) -> None:
        """Wait for named vector upserts before deleting obsolete points."""
        if records:
            await self.client.upsert(
                self.name,
                [
                    m.PointStruct(
                        id=c.key,
                        vector={k: payload_vector(k, v) for k, v in vectors.items()},
                        payload=asdict(c),
                    )
                    for c, vectors in records
                ],
                wait=True,
            )
        if remove:
            await self.client.delete(self.name, list(remove), wait=True)

    async def search(self, mode: str, vector: Vector, q: RetrievalQuery) -> list[Hit]:
        """Query a named vector with source restrictions applied before ranking.

        Args:
            mode: Configured representation name.
            vector: Query embedding in the selected space.
            q: Source scope, metadata constraints and result limit.

        Returns:
            Ranked passages with scores, or an empty list for an empty scope.

        Raises:
            ValueError: If the selected mode has no known similarity metric.
        """
        if mode not in metrics:
            raise ValueError("unsupported_mode")
        conditions = [
            m.FieldCondition(key="metadata." + k, match=m.MatchValue(value=v))
            for k, v in q.filters.items()
        ]
        if "*" not in q.sources:
            if not q.sources:
                return []
            conditions.append(
                m.FieldCondition(
                    key="source.connector", match=m.MatchAny(any=list(q.sources))
                )
            )
        r = await self.client.query_points(
            self.name,
            using=mode,
            query=payload_vector(mode, vector),
            query_filter=m.Filter(must=conditions),
            limit=q.top_k,
            with_payload=True,
        )
        return [Hit(passage(p.payload), p.score, metrics[mode]) for p in r.points]

    async def rebuild(self, records: list[Record]) -> None:
        """Stage and count a complete snapshot before publishing its alias."""
        from .administration import create, publish

        staged = await create(self.client, self.name, self.settings)
        candidate = QdrantIndex(self.client, staged)
        for i in range(0, len(records), 64):
            await candidate.write(records[i : i + 64], set())
        if (await self.client.count(staged, exact=True)).count != len(records):
            raise ValueError("incomplete_rebuild")
        await publish(self.client, self.name, staged)

    async def rollback(self) -> int:
        """Restore the rollback collection and return its exact point count."""
        from .administration import publish, targets

        target = (await targets(self.client)).get(self.name + "__rollback")
        if not target:
            raise ValueError("rollback_unavailable")
        await publish(self.client, self.name, target)
        return (await self.client.count(self.name, exact=True)).count

    async def close(self) -> None:
        """Release the underlying Qdrant client."""
        await self.client.close()
