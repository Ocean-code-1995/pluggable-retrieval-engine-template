"""Provide exact in-process storage for offline retrieval and tests."""

from ...domain.documents.chunk import Chunk
from ...domain.embeddings.specification import Vector
from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import Hit
from ...domain.retrieval.scoring import matches, metrics, similarity
from ...ports.storage.index import Record


class MemoryIndex:
    """Store passages and named vectors in replaceable memory snapshots."""

    def __init__(self) -> None:
        """Start with an empty mapping keyed by namespaced passage identity."""
        self.rows: dict[str, Record] = {}

    async def fetch(self, keys: list[str]) -> list[Chunk]:
        """Fetch existing passages by their namespaced storage keys."""
        return [self.rows[k][0] for k in keys if k in self.rows]

    async def rebuild(self, records: list[Record]) -> None:
        """Save the current snapshot before replacing all stored records."""
        self.backup = self.rows
        await self.write(records, set(self.rows))

    async def rollback(self) -> int:
        """Restore the previous snapshot and return its passage count."""
        if not hasattr(self, "backup"):
            raise ValueError("rollback_unavailable")
        self.rows, self.backup = self.backup, self.rows
        return len(self.rows)

    async def structure(self, sources: tuple[str, ...]) -> tuple[bool, bool]:
        """Report whether visible passages have ordering and heading metadata."""
        rows = [c for c, _ in self.rows.values() if matches(c, sources, {})]
        return any("chunk_index" in c.metadata for c in rows), any(
            c.metadata.get("header_hierarchy") for c in rows
        )

    async def scan(self) -> list[Chunk]:
        """Return the passages in the current snapshot."""
        return [r[0] for r in self.rows.values()]

    async def write(self, records: list[Record], remove: set[str]) -> None:
        """Apply removals and upserts to a new snapshot before publishing it."""
        updated = {k: v for k, v in self.rows.items() if k not in remove}
        updated.update({r[0].key: r for r in records})
        self.rows = updated

    async def replace(self, records: list[Record], expected: str | None) -> None:
        """Replace one document after checking replay and revision conflicts."""
        first = records[0][0]
        prior = [
            c
            for c, _ in self.rows.values()
            if (c.namespace, c.document_id) == (first.namespace, first.document_id)
        ]
        if {c.key: c.citation for c in prior} == {
            c.key: c.citation for c, _ in records
        }:
            return
        if (not prior and expected is not None) or any(
            expected is None
            or c.source.get("revision") != expected
            or expected == first.source["revision"]
            for c in prior
        ):
            raise ValueError("stale_revision")
        await self.write(records, {c.key for c in prior})

    async def search(self, mode: str, vector: Vector, q: RetrievalQuery) -> list[Hit]:
        """Score visible passages exactly and return the highest ranked matches."""
        if mode not in metrics:
            raise ValueError("unsupported_mode")
        hits = [
            Hit(c, similarity(mode, vector, v[mode]), metrics[mode])
            for c, v in self.rows.values()
            if matches(c, q.sources, q.filters)
        ]
        if mode == "sparse":
            hits = [h for h in hits if (h.score or 0) > 0]
        return sorted(hits, key=lambda h: (-(h.score or 0), h.chunk.key))[: q.top_k]

    async def close(self) -> None:
        """Complete the index lifecycle without external resources."""
        pass
