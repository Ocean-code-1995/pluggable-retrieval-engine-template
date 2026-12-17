from collections.abc import Iterator
from typing import Protocol

from ...domain.documents.chunk import Chunk


class ChunkSource(Protocol):
    def __iter__(self) -> Iterator[Chunk]: ...
