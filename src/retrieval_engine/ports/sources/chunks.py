"""Define the streaming boundary for preprocessed passage producers."""

from collections.abc import Iterator
from typing import Protocol

from ...domain.documents.chunk import Chunk


class ChunkSource(Protocol):
    """Supply prepared domain chunks lazily to batch ingestion."""

    def __iter__(self) -> Iterator[Chunk]:
        """Yield passages in producer order."""
        ...
