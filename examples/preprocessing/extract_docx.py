"""Recover section context from paragraphs and tables in source order."""

from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.table import Table


@dataclass(frozen=True)
class Block:
    """Represent a paragraph or table with its enclosing Word heading path."""

    headings: tuple[str, ...]
    text: str
    kind: str


def extract(path: Path) -> tuple[str, list[Block]]:
    """Extract the title and ordered body blocks from a Word document."""
    doc = Document(str(path))
    title = path.stem
    blocks = []
    headings: list[str] = []
    for item in doc.iter_inner_content():
        if isinstance(item, Table):
            header, *rows = [[c.text.strip() for c in row.cells] for row in item.rows]
            for row in rows:
                text = "; ".join(
                    f"{key}: {value}" for key, value in zip(header, row, strict=True)
                )
                blocks.append(Block(tuple(headings), text, "table_row"))
            continue
        text = item.text.strip()
        if not text:
            continue
        style = item.style.name if item.style else ""
        if style == "Title":
            title = text
        elif style.startswith("Heading "):
            level = int(style.split()[-1])
            if level > len(headings) + 1:
                raise ValueError("Skipped heading level")
            headings[level - 1 :] = [text]
        else:
            blocks.append(
                Block(
                    tuple(headings),
                    text,
                    "list_item" if style.startswith("List") else "paragraph",
                )
            )
    if not blocks:
        raise ValueError(f"No content in {path.name}")
    return title, blocks
