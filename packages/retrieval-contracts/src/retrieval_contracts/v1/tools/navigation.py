from pydantic import Field

from ..base import Key, Strict, Text


class ChunkRefV1(Strict):
    source_id: Key
    chunk_id: Key
    revision: Text | None = None
    citation_id: Text | None = None


class NeighborsV1(ChunkRefV1):
    before: int = Field(default=1, ge=0, le=2)
    after: int = Field(default=1, ge=0, le=2)
