"""Turn source documents into ordered, individually addressable passages."""

import re
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from typing import Any

from .chunk import Chunk, digest


@dataclass(frozen=True)
class Document:
    """Hold unsplit source text until the ingestion policy selects a splitter."""

    id: str
    content: str
    source: dict[str, Any]
    metadata: dict[str, Any]

    def chunks(
        self, splitter: Callable[["Document"], Iterable[str]]
    ) -> Iterator[Chunk]:
        """Yield position-keyed passages, rejecting blank splitter output."""
        for i, content in enumerate(splitter(self)):
            if not content.strip():
                raise ValueError("blank_content")
            key = digest([self.source["connector"], self.id, i])[:32]
            yield Chunk(
                key, self.id, content, self.source, self.metadata | {"chunk_index": i}
            )


def paragraphs(document: Document) -> list[str]:
    """Split text at blank lines while preserving paragraph interiors."""
    return re.split(r"\n\s*\n", document.content.strip())
