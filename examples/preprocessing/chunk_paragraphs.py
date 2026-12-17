import re
import unicodedata
from collections import Counter

from retrieval_contracts.v1 import ChunkV1

from examples.connectors.paragraphs import prepare


def count(text: str) -> int:
    return len(re.findall(r"\w+", text.casefold()))


def slug(text):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "-", ascii_text.lower()).strip("-") or "body"


def chunks(document, blocks, policy):
    sections = {}
    ordinals = Counter()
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
