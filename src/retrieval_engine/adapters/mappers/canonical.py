"""Translate validated v1 inputs into transport-independent ingestion records."""

from retrieval_contracts.v1.chunk import ChunkV1
from retrieval_contracts.v1.document import DocumentV1

from ...domain.documents.chunk import Chunk, digest
from ...domain.documents.document import Document


def to_chunk(record: ChunkV1) -> Chunk:
    """Map a validated passage and derive a stable positional ID when absent."""
    meta = record.metadata.model_dump(exclude_none=True, exclude_defaults=True)
    key = record.id
    if not key:
        if "chunk_index" not in meta:
            raise ValueError("missing_chunk_key")
        key = digest(
            [record.source.connector, record.document_id, meta["chunk_index"]]
        )[:32]
    return Chunk(
        key,
        record.document_id,
        record.page_content,
        record.source.model_dump(exclude_none=True),
        meta,
    )


def to_document(doc: DocumentV1) -> Document:
    """Convert a wire document to the domain representation for splitting."""
    return Document(
        doc.id,
        doc.content,
        doc.source.model_dump(exclude_none=True),
        doc.metadata.model_dump(exclude_defaults=True, exclude_none=True),
    )
