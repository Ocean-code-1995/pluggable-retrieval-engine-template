from typing import Literal

from ..base import Key, Strict, Versioned
from .discovery import SourceInfoV1
from .documents import DocumentInfoV1, SectionV1


class EvidenceSourceV1(DocumentInfoV1):
    section: str | None = None
    page: int | None = None


class EvidenceV1(Strict):
    citation_id: str
    chunk_id: Key
    document_id: Key
    content: str
    rank: int
    source: EvidenceSourceV1


class AgentResultMetadataV1(Strict):
    request_id: str
    returned: int
    truncated: bool
    next_cursor: str | None = None


class AgentSearchResultV1(Versioned):
    status: Literal["success", "no_results", "budget_exhausted"]
    results: list[EvidenceV1]
    meta: AgentResultMetadataV1


class CatalogResultV1(Versioned):
    status: Literal["success", "no_results", "budget_exhausted"]
    meta: AgentResultMetadataV1
    results: list[SourceInfoV1 | DocumentInfoV1 | SectionV1]
