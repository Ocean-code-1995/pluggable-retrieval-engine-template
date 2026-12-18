"""Exchange ingestion batches and write receipts with API clients."""

from pydantic import Field

from .base import Strict
from .chunk import ChunkV1
from .document import DocumentV1


class IngestChunksRequest(Strict):
    """Submit already prepared passages to the chunk ingestion endpoint."""

    chunks: list[ChunkV1] = Field(min_length=1, max_length=500)


class IngestDocumentsRequest(Strict):
    """Submit documents for splitting under the active ingestion policy."""

    documents: list[DocumentV1] = Field(min_length=1, max_length=500)


class WriteResultV1(Strict):
    """Report the identifiers and counts acknowledged by a write operation."""

    ids: list[str]
    acknowledged: int
    unchanged: int = 0
