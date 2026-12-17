from ...domain.documents.chunk import Chunk
from ...ports.storage.index import DocumentReplacer
from ..indexing.index_chunks import IndexChunks


async def replace_document(
    target: DocumentReplacer,
    indexing: IndexChunks,
    chunks: list[Chunk],
    expected: str | None,
):
    revisions = {
        (
            c.namespace,
            c.document_id,
            c.source.get("external_id"),
            c.source.get("revision"),
        )
        for c in chunks
    }
    if len(revisions) != 1 or not chunks[0].source.get("revision"):
        raise ValueError("mixed_revision")
    positions = [
        c.metadata["chunk_index"] for c in chunks if "chunk_index" in c.metadata
    ]
    if len(set(positions)) != len(positions):
        raise ValueError("ambiguous_positions")
    await target.replace(await indexing.prepare(chunks), expected)
