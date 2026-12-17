from ...domain.retrieval.result import Hit
from ...domain.retrieval.scoring import matches, metrics, similarity


class MemoryIndex:
    def __init__(self):
        self.rows = {}

    async def fetch(self, keys):
        return [self.rows[k][0] for k in keys if k in self.rows]

    async def rebuild(self, records):
        self.backup = self.rows
        await self.write(records, set(self.rows))

    async def rollback(self):
        if not hasattr(self, "backup"):
            raise ValueError("rollback_unavailable")
        self.rows, self.backup = self.backup, self.rows
        return len(self.rows)

    async def structure(self, sources):
        rows = [c for c, _ in self.rows.values() if matches(c, sources, {})]
        return any("chunk_index" in c.metadata for c in rows), any(
            c.metadata.get("header_hierarchy") for c in rows
        )

    async def scan(self):
        return [r[0] for r in self.rows.values()]

    async def write(self, records, remove):
        updated = {k: v for k, v in self.rows.items() if k not in remove}
        updated.update({r[0].key: r for r in records})
        self.rows = updated

    async def replace(self, records, expected):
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

    async def search(self, mode, vector, q):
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

    async def close(self):
        pass
