"""Independent indexes with revision checks. Writes are not transactional."""

import asyncio


class PartitionedIndex:
    def __init__(self, parts):
        self.parts = parts
        self.routes = {mode: index for modes, index in parts for mode in modes}
        self.lock = asyncio.Lock()
        self.failed = False

    async def close(self):
        await asyncio.gather(*(i.close() for _, i in self.parts))

    async def _consistent(self, method, *args):
        if self.failed:
            raise ValueError("index_repair_required")
        groups = await asyncio.gather(
            *(getattr(i, method)(*args) for _, i in self.parts)
        )
        reference = {c.key: c for c in groups[0]}
        if any({c.key: c for c in rows} != reference for rows in groups[1:]):
            raise ValueError("inconsistent_chunk_revision")
        return groups[0]

    async def scan(self):
        async with self.lock:
            return await self._consistent("scan")

    async def fetch(self, keys):
        async with self.lock:
            return await self._consistent("fetch", keys)

    async def structure(self, sources):
        return await self.parts[0][1].structure(sources)

    async def write(self, records, remove):
        async with self.lock:
            if self.failed:
                raise ValueError("index_repair_required")
            self.failed = True
            for modes, index in self.parts:
                await index.write(
                    [(c, {k: v[k] for k in modes}) for c, v in records], remove
                )
            self.failed = False

    async def search(self, mode, vector, q):
        async with self.lock:
            hits = await self.routes[mode].search(mode, vector, q)
            if hits:
                chunks = await self._consistent("fetch", [h.chunk.key for h in hits])
                if {c.key: c for c in chunks} != {h.chunk.key: h.chunk for h in hits}:
                    raise ValueError("inconsistent_chunk_revision")
            elif self.failed:
                raise ValueError("index_repair_required")
            return hits
