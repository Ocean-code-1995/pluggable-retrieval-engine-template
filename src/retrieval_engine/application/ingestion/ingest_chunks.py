"""Coordinate validation, replay and mutation of source-scoped passages."""

import asyncio
from collections.abc import AsyncIterator, Iterable
from dataclasses import dataclass
from itertools import batched

from ...domain.documents.chunk import Chunk
from ...ports.embeddings.combined import Encoder
from ...ports.sources.chunks import ChunkSource
from ...ports.storage.index import DocumentReplacer, Index
from ..indexing.index_chunks import IndexChunks
from .replace_document import replace_document


@dataclass
class Outcome:
    """Report passage identifiers and changed versus unchanged counts."""

    ids: list[str]
    acknowledged: int
    unchanged: int


class Ingest:
    """Serialize mutations and detect conflicting identities before indexing."""

    def __init__(
        self,
        index: Index,
        encoder: Encoder,
        batch_size: int,
        deduplication: bool = True,
    ) -> None:
        """Bind the storage and encoding ports to a shared batch policy."""
        self.deduplication = deduplication
        self.index = index
        self.indexing = IndexChunks(encoder, index, batch_size)
        self.batch = batch_size
        self.lock = asyncio.Lock()

    async def stream(
        self, source: ChunkSource, *, validate: bool = False
    ) -> AsyncIterator[Outcome]:
        """Yield a receipt for each bounded batch from the input connector.

        Yields:
            One outcome per processed batch. Earlier batches may already
            be committed when a later batch fails.
        """
        for batch in batched(source, self.batch):
            yield await self.execute(list(batch), validate=validate)

    async def execute(
        self,
        chunks: Iterable[Chunk],
        *,
        validate: bool = False,
        replace: bool = False,
        expected: str | None = None,
    ) -> Outcome:
        """Validate identities and apply one ingestion batch under the write lock.

        Args:
            chunks: Passages with connector-scoped identifiers.
            validate: Encode ordinary upserts without persisting them.
            replace: Use the document replacement capability.
            expected: Prior revision required for replacement.

        Returns:
            Passage identifiers and counts for this batch.

        Raises:
            ValueError: For empty batches, conflicting identities or unsupported replacement.
        """
        async with self.lock:
            incoming: dict[str, Chunk] = {}
            for c in chunks:
                if c.key in incoming and (
                    not self.deduplication or c != incoming[c.key]
                ):
                    raise ValueError("conflicting_ids")
                incoming[c.key] = c
            if not incoming:
                raise ValueError("empty_batch")
            current = {c.key: c for c in await self.index.fetch(list(incoming))}
            if any(
                k in current and current[k].document_id != c.document_id
                for k, c in incoming.items()
            ):
                raise ValueError("id_conflict")
            changed = [c for k, c in incoming.items() if current.get(k) != c]
            if replace:
                if not isinstance(self.index, DocumentReplacer):
                    raise ValueError("unsupported_replacement")
                await replace_document(
                    self.index, self.indexing, list(incoming.values()), expected
                )
            else:
                rows = await self.indexing.prepare(
                    list(incoming.values()) if validate else changed
                )
                if not validate:
                    await self.indexing.upsert(rows)
            return Outcome(
                [c.id for c in incoming.values()],
                0 if validate else len(changed),
                len(incoming) - len(changed),
            )

    async def delete(self, source: str, key: str, document: bool = False) -> int:
        """Delete a passage or document within one connector and return its size."""
        async with self.lock:
            keys = {
                c.key
                for c in await self.index.scan()
                if c.namespace == source
                and (c.document_id if document else c.id) == key
            }
            await self.index.write([], keys)
            return len(keys)
