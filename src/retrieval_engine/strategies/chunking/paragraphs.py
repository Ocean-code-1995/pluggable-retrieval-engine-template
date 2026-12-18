"""Offer whole-document and paragraph policies to the engine factory."""

from ...domain.documents.document import Document
from ...domain.documents.document import paragraphs as paragraphs


def whole(document: Document) -> list[str]:
    """Treat the entire document as one passage."""
    return [document.content]
