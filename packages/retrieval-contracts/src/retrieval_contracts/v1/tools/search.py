from pydantic import Field

from ..base import Key, Strict, Text
from ..retrieval import Filters, RetrievalQueryV1


class SearchKnowledgeInputV1(RetrievalQueryV1):
    top_k: int = Field(default=5, ge=1, le=10)
    language: Text | None = None


class PageInput(Strict):
    limit: int = Field(default=10, ge=1, le=50)
    cursor: Text | None = None


class MetadataSearchV1(PageInput):
    filters: Filters = Field(min_length=1)
    source_id: Key | None = None
