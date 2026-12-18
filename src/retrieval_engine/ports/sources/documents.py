"""Separate document ingestion into source, transformation and splitting ports."""

from collections.abc import Iterable, Iterator
from typing import Protocol

from ...domain.documents.document import Document


class DocumentSource(Protocol):
    """Stream unsplit documents into the preprocessing pipeline."""

    def __iter__(self) -> Iterator[Document]:
        """Yield source documents without requiring a materialized corpus."""
        ...


class DocumentTransformer(Protocol):
    """Customize document preparation before splitting."""

    def __call__(self, document: Document) -> Document:
        """Return the document to pass to the chunking policy."""
        ...


class Chunker(Protocol):
    """Define a splitting policy independent of source parsing."""

    def __call__(self, document: Document) -> Iterable[str]:
        """Yield ordered text fragments for a single document."""
        ...
