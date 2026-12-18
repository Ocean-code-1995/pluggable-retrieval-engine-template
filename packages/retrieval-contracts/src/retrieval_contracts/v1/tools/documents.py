"""Exchange document references, metadata and section navigation results."""

from ..base import Key, Strict, Text
from .search import PageInput


class DocumentRefV1(Strict):
    """Identify a document within an authorized source."""

    source_id: Key
    document_id: Key
    revision: Text | None = None


class SectionsV1(DocumentRefV1, PageInput):
    """Request a page of headings from a source document."""

    pass


class DocumentInfoV1(DocumentRefV1):
    """Return document attributes for agent navigation."""

    title: str | None = None
    language: str | None = None


class SectionV1(Strict):
    """Link a heading to the passage where its section begins."""

    section_id: str
    heading: str
    level: int
    chunk_id: Key
