import re
from dataclasses import dataclass
from typing import Any

from .chunk import Chunk, digest


@dataclass(frozen=True)
class Document:
    id: str
    content: str
    source: dict[str, Any]
    metadata: dict[str, Any]

    def chunks(self, splitter):
        for i, content in enumerate(splitter(self)):
            if not content.strip():
                raise ValueError("blank_content")
            key = digest([self.source["connector"], self.id, i])[:32]
            yield Chunk(
                key, self.id, content, self.source, self.metadata | {"chunk_index": i}
            )


def paragraphs(document: Document) -> list[str]:
    return re.split(r"\n\s*\n", document.content.strip())
