"""Constrain passage lookups and neighboring context requests."""

from pydantic import Field

from ..base import Key, Strict, Text


class ChunkRefV1(Strict):
    """Locate a passage within its source and optionally check freshness."""

    source_id: Key
    chunk_id: Key
    revision: Text | None = None
    citation_id: Text | None = None


class NeighborsV1(ChunkRefV1):
    """Specify how much context to fetch around a passage."""

    before: int = Field(default=1, ge=0, le=2)
    after: int = Field(default=1, ge=0, le=2)
