"""Check passage fidelity after splitting long Word paragraphs."""

from examples.datasets.schema import resolve
from examples.preprocessing.chunk_paragraphs import count
from examples.preprocessing.export_chunks import process


def test_long_paragraph() -> None:
    """Split oversized paragraphs while preserving fitting text."""
    docs, rows = process(resolve("northstar"))
    split = [
        r
        for r in rows
        if r.id and r.id.startswith("employee-handbook-course-approval-")
    ]
    assert len(split) == 2
    assert " ".join(r.metadata.text_body or "" for r in split) in docs[0].content
    assert all(
        r.page_content.startswith("Learning and development\nCourse approval\n")
        for r in split
    )
    assert all(r.metadata.n_tokens == count(r.page_content) <= 48 for r in rows)
    assert rows[2].metadata.text_body is not None
    assert rows[2].metadata.text_body in docs[0].content
