"""Verify the document parser's hierarchy and table handling."""

from pathlib import Path

from examples.preprocessing.extract_docx import extract

ROOT = Path("examples/datasets/northstar/documents")


def test_structure() -> None:
    """Check heading paths and table content in extracted Word blocks."""
    title, blocks = extract(ROOT / "employee_handbook.docx")
    assert title == "Employee Handbook"
    assert blocks[2].headings == ("Employment Conditions", "Annual Leave")
    assert "30 days" in blocks[2].text
    assert sum(b.kind == "list_item" for b in blocks) == 3
    assert any(
        b.kind == "table_row"
        and "Facilities desk" in b.text
        and "Desk allocation" in b.text
        for b in blocks
    )
    assert blocks[-1].headings == ("Learning and development", "Study groups")
