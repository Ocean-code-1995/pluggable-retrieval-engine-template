from dataclasses import dataclass

from docx import Document
from docx.table import Table


@dataclass(frozen=True)
class Block:
    headings: tuple[str, ...]
    text: str
    kind: str


def extract(path):
    doc = Document(path)
    title = path.stem
    blocks = []
    headings = []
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
        style = item.style.name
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
