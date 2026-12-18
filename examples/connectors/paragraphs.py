"""Upstream producer example. Supply the active tokenizer including prefixes."""

import re
from collections.abc import Callable, Iterable, Iterator

from retrieval_contracts.v1 import ChunkV1, SourceV1


def fragments(paragraph: str, fits: Callable[[str], bool]) -> Iterator[str]:
    """Yield a fitting paragraph intact or subdivide it by sentence and word."""
    if fits(paragraph):
        yield paragraph
        return
    pending = ""
    for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
        candidate = f"{pending} {sentence}".strip()
        if fits(candidate):
            pending = candidate
            continue
        if pending:
            yield pending
        pending = ""
        for token in sentence.split():
            candidate = f"{pending} {token}".strip()
            if fits(candidate):
                pending = candidate
                continue
            if pending:
                yield pending
            pending = ""
            for char in token:
                if not fits(pending + char):
                    if not pending or not fits(char):
                        raise ValueError("unsplittable_token")
                    yield pending
                    pending = ""
                pending += char
    if pending:
        yield pending


def prepare(
    document_id: str,
    source: SourceV1,
    paragraphs: Iterable[tuple[list[str], str]],
    count: Callable[[str], int],
    limit: int,
    tokenizer: str,
) -> Iterator[ChunkV1]:
    """Preserve headings and split only paragraphs that exceed the token budget."""
    position = 0
    for headings, body in paragraphs:
        prefix = "".join(h + "\n" for h in headings)
        if count(prefix) >= limit:
            raise ValueError("heading_overflow")

        def fits(value: str, heading: str = prefix) -> bool:
            """Include the heading prefix when measuring a candidate fragment."""
            return count(heading + value) <= limit

        for text in fragments(body, fits):
            yield ChunkV1.model_validate(
                dict(
                    schema_version="1.0",
                    document_id=document_id,
                    source=source,
                    page_content=prefix + text,
                    metadata=dict(
                        text_body=text,
                        chunk_index=position,
                        chunking_version="1",
                        chunking_strategy="paragraph",
                        tokenizer=tokenizer,
                        n_tokens=count(prefix + text),
                        header_hierarchy=[
                            dict(level=i, text=h) for i, h in enumerate(headings, 1)
                        ],
                    ),
                )
            )
            position += 1


if __name__ == "__main__":
    for row in prepare(
        "hours",
        SourceV1(connector="library", external_id="hours"),
        [(["Library", "Hours"], "Open weekdays. Closed weekends.")],
        lambda s: len(s.split()),
        5,
        "words",
    ):
        print(row.model_dump_json(exclude_none=True))
