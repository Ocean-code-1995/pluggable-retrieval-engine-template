"""Convert structural Word blocks to stable, heading-aware passage records."""

import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Iterator

from retrieval_contracts.v1 import ChunkV1
from retrieval_contracts.v1.document import DocumentV1

from examples.connectors.paragraphs import prepare
from examples.datasets.schema import Processing
from examples.preprocessing.extract_docx import Block


def count(text: str) -> int:
    """Count word tokens for the deterministic preprocessing example."""
    return len(re.findall(r"\w+", text.casefold()))


def slug(text: str) -> str:
    """Normalize heading text into a portable passage identifier component."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "-", ascii_text.lower()).strip("-") or "body"


def chunks(
    document: DocumentV1, blocks: Iterable[Block], policy: Processing
) -> Iterator[ChunkV1]:
    """Yield budgeted passages with heading paths and document-wide positions."""
    sections: dict[tuple[str, ...], int] = {}
    ordinals: Counter[str] = Counter()
    position = 0
    for block in blocks:
        section = sections.setdefault(block.headings, len(sections) + 1)
        key = slug(block.headings[-1] if block.headings else "body")
        parts = prepare(
            document.id,
            document.source,
            [(list(block.headings), block.text)],
            count,
            policy.max_tokens,
            policy.tokenizer,
        )
        for part in parts:
            ordinals[key] += 1
            row = part.model_dump(exclude_none=True)
            row["id"] = f"{document.id}-{key}-{ordinals[key]:03}"
            row["metadata"].update(
                document.metadata.model_dump(exclude_none=True, exclude_defaults=True),
                chunk_index=position,
                section_number=section,
                block_type=block.kind,
                chunking_version=policy.version,
            )
            yield ChunkV1.model_validate(row)
            position += 1
