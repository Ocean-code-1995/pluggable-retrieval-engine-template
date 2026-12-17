from pydantic import Field, PositiveInt

from .base import Key, Strict, Text, Versioned
from .metadata import ChunkMetadataV1
from .source import SourceV1

type Filters = dict[Key, str | int | bool]


class RetrievalQueryV1(Strict):
    query: Text = Field(max_length=4000)
    top_k: int = Field(default=5, ge=1, le=100)
    filters: Filters = Field(default_factory=dict)
    source_id: Key | None = None


class HitV1(Strict):
    citation_id: Key
    chunk_id: Key
    document_id: Key
    content: Text
    source: SourceV1
    metadata: ChunkMetadataV1
    rank: PositiveInt
    score: float | None = None
    metric: str | None = None
    higher_is_better: bool | None = None


class RetrievalResultV1(Versioned):
    hits: list[HitV1]
    request_id: str
