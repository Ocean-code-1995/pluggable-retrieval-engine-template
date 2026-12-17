from collections.abc import Iterable, Iterator
from typing import Protocol

from ...domain.documents.document import Document


class DocumentSource(Protocol):
    def __iter__(self) -> Iterator[Document]: ...


class DocumentTransformer(Protocol):
    def __call__(self, document: Document) -> Document: ...


class Chunker(Protocol):
    def __call__(self, document: Document) -> Iterable[str]: ...
