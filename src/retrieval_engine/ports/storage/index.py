"""Separate vector lookup, passage access and write capabilities."""

from typing import Protocol, runtime_checkable

from ...domain.documents.chunk import Chunk
from ...domain.embeddings.specification import Vector
from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import Hit

type Record = tuple[Chunk, dict[str, Vector]]


class VectorSearch(Protocol):
    """Expose a single named representation to retrieval strategies."""

    async def search(self, mode: str, vector: Vector, q: RetrievalQuery) -> list[Hit]:
        """Rank visible matches under the query filters and result limit."""
        ...


class IndexReader(Protocol):
    """Read stored passages without exposing provider payloads."""

    async def fetch(self, keys: list[str]) -> list[Chunk]:
        """Return passages found under the requested storage keys."""
        ...

    async def scan(self) -> list[Chunk]:
        """Read every passage in the active index snapshot."""
        ...


class IndexWriter(Protocol):
    """Persist encoded passages and manage the writer lifetime."""

    async def write(self, records: list[Record], remove: set[str]) -> None:
        """Apply encoded upserts and removals identified by storage key."""
        ...

    async def close(self) -> None:
        """Release resources associated with the index."""
        ...


class Index(VectorSearch, IndexReader, IndexWriter, Protocol):
    """Combine storage operations required by ingestion and retrieval."""

    pass


class SearchIndex(Index, Protocol):
    """Add source-aware navigation discovery to the engine storage interface."""

    async def structure(self, sources: tuple[str, ...]) -> tuple[bool, bool]:
        """Report whether visible passages support ordering and section browsing."""
        ...


@runtime_checkable
class DocumentReplacer(Protocol):
    """Advertise support for replacing an entire document revision."""

    async def replace(self, records: list[Record], expected: str | None) -> None:
        """Replace all passages subject to the expected prior revision."""
        ...
