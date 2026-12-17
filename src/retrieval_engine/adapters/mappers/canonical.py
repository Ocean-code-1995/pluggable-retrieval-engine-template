from ...domain.documents.chunk import Chunk, digest
from ...domain.documents.document import Document


def to_chunk(record):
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


def to_document(doc) -> Document:
    return Document(
        doc.id,
        doc.content,
        doc.source.model_dump(exclude_none=True),
        doc.metadata.model_dump(exclude_defaults=True, exclude_none=True),
    )
