"""Specify semantic and metadata query inputs for read-only tools."""

from pydantic import Field

from ..base import Key, Strict, Text
from ..retrieval import Filters, RetrievalQueryV1


class SearchKnowledgeInputV1(RetrievalQueryV1):
    """Bound a semantic tool query and its optional filters."""

    top_k: int = Field(default=5, ge=1, le=10)
    language: Text | None = None


class PageInput(Strict):
    """Share pagination constraints across discovery tools."""

    limit: int = Field(default=10, ge=1, le=50)
    cursor: Text | None = None


class MetadataSearchV1(PageInput):
    """Select passages by metadata without computing query embeddings."""

    filters: Filters = Field(min_length=1)
    source_id: Key | None = None
