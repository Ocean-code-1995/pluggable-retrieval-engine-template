"""Validate upstream passage preparation independently of model inference."""

from runpy import run_path

import pytest
from retrieval_contracts.v1 import SourceV1
from retrieval_contracts.v1.chunk import ChunkV1


def test_structure() -> None:
    """Verify that the producer preserves paragraph and heading structure."""
    prepare = run_path("examples/connectors/paragraphs.py")["prepare"]

    def chunks(limit: int) -> list[ChunkV1]:
        """Generate example passages under a selected token limit."""
        return list(
            prepare(
                "d",
                SourceV1(connector="x", external_id="d"),
                [(["A", "B"], "One. Two. Three four five six."), (["C"], "short")],
                lambda t: len(t.split()),
                limit,
                "words",
            )
        )

    rows = chunks(4)
    assert [r.metadata.text_body for r in rows] == [
        "One. Two.",
        "Three four",
        "five six.",
        "short",
    ]
    assert rows[0].page_content == "A\nB\nOne. Two."
    assert all(
        c.metadata.n_tokens is not None
        and c.metadata.n_tokens <= 4
        and c.metadata.chunk_index == i
        for i, c in enumerate(rows)
    )
    with pytest.raises(ValueError, match="heading_overflow"):
        chunks(2)
