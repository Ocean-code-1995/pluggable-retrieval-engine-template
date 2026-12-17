from pydantic import Field

from .base import Strict
from .chunk import ChunkV1
from .document import DocumentV1


class IngestChunksRequest(Strict):
    chunks: list[ChunkV1] = Field(min_length=1, max_length=500)


class IngestDocumentsRequest(Strict):
    documents: list[DocumentV1] = Field(min_length=1, max_length=500)


class WriteResultV1(Strict):
    ids: list[str]
    acknowledged: int
    unchanged: int = 0
