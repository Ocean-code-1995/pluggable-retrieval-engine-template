from typing import Protocol, runtime_checkable

from ...domain.documents.chunk import Chunk
from ...domain.embeddings.specification import Vector
from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import Hit

type Record = tuple[Chunk, dict[str, Vector]]


class VectorSearch(Protocol):
    async def search(
        self, mode: str, vector: Vector, q: RetrievalQuery
    ) -> list[Hit]: ...


class IndexReader(Protocol):
    async def fetch(self, keys: list[str]) -> list[Chunk]: ...
    async def scan(self) -> list[Chunk]: ...


class IndexWriter(Protocol):
    async def write(self, records: list[Record], remove: set[str]) -> None: ...
    async def close(self) -> None: ...


class Index(VectorSearch, IndexReader, IndexWriter, Protocol):
    pass


@runtime_checkable
class DocumentReplacer(Protocol):
    async def replace(self, records: list[Record], expected: str | None) -> None: ...
