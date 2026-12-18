"""Independent indexes with revision checks. Writes are not transactional."""

import asyncio

from ...domain.documents.chunk import Chunk
from ...domain.embeddings.specification import Vector
from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import Hit
from ...ports.storage.index import Record, SearchIndex


class PartitionedIndex:
    """Route named representations to independent indexes with revision checks."""

    def __init__(self, parts: list[tuple[tuple[str, ...], SearchIndex]]) -> None:
        """Build a routing table and a shared guard for partition operations."""
        self.parts = parts
        self.routes = {mode: index for modes, index in parts for mode in modes}
        self.lock = asyncio.Lock()
        self.failed = False

    async def close(self) -> None:
        """Close every underlying index concurrently."""
        await asyncio.gather(*(i.close() for _, i in self.parts))

    async def _consistent(self, keys: list[str] | None = None) -> list[Chunk]:
        """Reject divergent snapshots or reads after a partially failed write."""
        if self.failed:
            raise ValueError("index_repair_required")
        groups = await asyncio.gather(
            *((i.scan() if keys is None else i.fetch(keys)) for _, i in self.parts)
        )
        reference = {c.key: c for c in groups[0]}
        if any({c.key: c for c in rows} != reference for rows in groups[1:]):
            raise ValueError("inconsistent_chunk_revision")
        return groups[0]

    async def scan(self) -> list[Chunk]:
        """Verify passage equality across partitions before returning a snapshot."""
        async with self.lock:
            return await self._consistent()

    async def fetch(self, keys: list[str]) -> list[Chunk]:
        """Fetch existing passages by their namespaced storage keys."""
        async with self.lock:
            return await self._consistent(keys)

    async def structure(self, sources: tuple[str, ...]) -> tuple[bool, bool]:
        """Report whether visible passages have ordering and heading metadata."""
        return await self.parts[0][1].structure(sources)

    async def write(self, records: list[Record], remove: set[str]) -> None:
        """Write each partition's vectors and block reads on partial failure."""
        async with self.lock:
            if self.failed:
                raise ValueError("index_repair_required")
            self.failed = True
            for modes, index in self.parts:
                await index.write(
                    [(c, {k: v[k] for k in modes}) for c, v in records], remove
                )
            self.failed = False

    async def search(self, mode: str, vector: Vector, q: RetrievalQuery) -> list[Hit]:
        """Query the owning partition and check returned revisions across stores."""
        async with self.lock:
            hits = await self.routes[mode].search(mode, vector, q)
            if hits:
                chunks = await self._consistent([h.chunk.key for h in hits])
                if {c.key: c for c in chunks} != {h.chunk.key: h.chunk for h in hits}:
                    raise ValueError("inconsistent_chunk_revision")
            elif self.failed:
                raise ValueError("index_repair_required")
            return hits
