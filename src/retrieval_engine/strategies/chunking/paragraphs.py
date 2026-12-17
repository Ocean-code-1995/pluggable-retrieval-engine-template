from ...domain.documents.document import Document
from ...domain.documents.document import paragraphs as paragraphs


def whole(document: Document) -> list[str]:
    return [document.content]
