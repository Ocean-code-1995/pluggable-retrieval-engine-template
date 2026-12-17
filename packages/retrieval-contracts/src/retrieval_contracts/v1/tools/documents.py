from ..base import Key, Strict, Text
from .search import PageInput


class DocumentRefV1(Strict):
    source_id: Key
    document_id: Key
    revision: Text | None = None


class SectionsV1(DocumentRefV1, PageInput):
    pass


class DocumentInfoV1(DocumentRefV1):
    title: str | None = None
    language: str | None = None


class SectionV1(Strict):
    section_id: str
    heading: str
    level: int
    chunk_id: Key
