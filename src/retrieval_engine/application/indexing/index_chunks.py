"""Bridge document encoding and storage writes for the ingestion service."""

from dataclasses import dataclass

from ...domain.documents.chunk import Chunk
from ...ports.embeddings.combined import Encoder
from ...ports.storage.index import IndexWriter, Record


@dataclass
class IndexChunks:
    """Coordinate document encoding and batched writes through storage ports."""

    encoder: Encoder
    index: IndexWriter
    batch: int

    async def prepare(self, chunks: list[Chunk]) -> list[Record]:
        """Pair each chunk with its vectors, rejecting a batch length mismatch."""
        vectors = await self.encoder.encode([c.content for c in chunks], query=False)
        return list(zip(chunks, vectors, strict=True))

    async def upsert(self, rows: list[Record]) -> None:
        """Persist encoded rows in batches without removing other passages."""
        for i in range(0, len(rows), self.batch):
            await self.index.write(rows[i : i + self.batch], set())
