"""Connect raw document producers to chunk-based indexing."""

from collections.abc import Iterator

from ...domain.documents.chunk import Chunk
from ...ports.sources.documents import Chunker, DocumentSource, DocumentTransformer


def prepare_documents(
    documents: DocumentSource,
    chunker: Chunker,
    transform: DocumentTransformer | None = None,
) -> Iterator[Chunk]:
    """Transform and split source documents lazily for chunk ingestion."""
    for doc in documents:
        if transform:
            doc = transform(doc)
        yield from doc.chunks(chunker)
