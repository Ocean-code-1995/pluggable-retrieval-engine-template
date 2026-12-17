from dataclasses import asdict

from qdrant_client import AsyncQdrantClient
from qdrant_client import models as m

from ....domain.documents.chunk import Chunk
from ....domain.retrieval.result import Hit
from ....domain.retrieval.scoring import metrics


def payload_vector(mode, v):
    if mode == "sparse":
        return m.SparseVector(indices=list(v), values=list(v.values()))
    return v


class QdrantIndex:
    settings: dict

    def __init__(self, client, name):
        self.client = client
        self.name = name

    @classmethod
    async def open(cls, s, spec):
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

    async def fetch(self, keys):
        points = await self.client.retrieve(
            self.name, ids=keys, with_payload=True, with_vectors=False
        )
        return [Chunk(**p.payload) for p in points]

    async def structure(self, sources):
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

        async def exists(key):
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

    async def scan(self):
        out: list[Chunk] = []
        offset = None
        while True:
            points, offset = await self.client.scroll(
                self.name, offset=offset, limit=256, with_vectors=False
            )
            out.extend(Chunk(**p.payload) for p in points)
            if offset is None:
                return out

    async def write(self, records, remove):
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

    async def search(self, mode, vector, q):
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
        return [Hit(Chunk(**p.payload), p.score, metrics[mode]) for p in r.points]

    async def rebuild(self, records):
        from .administration import create, publish

        staged = await create(self.client, self.name, self.settings)
        candidate = QdrantIndex(self.client, staged)
        for i in range(0, len(records), 64):
            await candidate.write(records[i : i + 64], set())
        if (await self.client.count(staged, exact=True)).count != len(records):
            raise ValueError("incomplete_rebuild")
        await publish(self.client, self.name, staged)

    async def rollback(self):
        from .administration import publish, targets

        target = (await targets(self.client)).get(self.name + "__rollback")
        if not target:
            raise ValueError("rollback_unavailable")
        await publish(self.client, self.name, target)
        return (await self.client.count(self.name, exact=True)).count

    async def close(self):
        await self.client.close()
