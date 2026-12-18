"""Define the evidence and pagination envelopes exposed to agents."""

from typing import Literal

from ..base import Key, Strict, Versioned
from .discovery import SourceInfoV1
from .documents import DocumentInfoV1, SectionV1


class EvidenceSourceV1(DocumentInfoV1):
    """Describe where an agent can trace a cited passage."""

    section: str | None = None
    page: int | None = None


class EvidenceV1(Strict):
    """Preserve passage identity and provenance when projecting search hits."""

    citation_id: str
    chunk_id: Key
    document_id: Key
    content: str
    rank: int
    source: EvidenceSourceV1


class AgentResultMetadataV1(Strict):
    """Report response limits and continuation state to the agent."""

    request_id: str
    returned: int
    truncated: bool
    next_cursor: str | None = None


class AgentSearchResultV1(Versioned):
    """Deliver evidence and response metadata from a knowledge query."""

    status: Literal["success", "no_results", "budget_exhausted"]
    results: list[EvidenceV1]
    meta: AgentResultMetadataV1


class CatalogResultV1(Versioned):
    """Return a page of discovery or navigation records."""

    status: Literal["success", "no_results", "budget_exhausted"]
    meta: AgentResultMetadataV1
    results: list[SourceInfoV1 | DocumentInfoV1 | SectionV1]
