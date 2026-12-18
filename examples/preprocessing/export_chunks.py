"""Bridge synthetic Word extraction and the versioned retrieval contracts."""

import json
from collections.abc import Sequence
from pathlib import Path

from retrieval_contracts.v1 import DocumentV1, SourceV1
from retrieval_contracts.v1.chunk import ChunkV1

from examples.datasets.schema import load

from .chunk_paragraphs import chunks
from .extract_docx import extract


def process(root: Path) -> tuple[list[DocumentV1], list[ChunkV1]]:
    """Extract versioned documents and check passage identities across all files."""
    manifest = load(root)
    docs = []
    rows: list[ChunkV1] = []
    for file, language in manifest.documents.files.items():
        relative = Path(manifest.documents.directory) / file
        title, blocks = extract(root / relative)
        key = Path(file).stem.replace("_", "-")
        source = SourceV1(
            connector=manifest.name,
            external_id=key,
            uri=relative.as_posix(),
            revision=manifest.version,
        )
        content = []
        previous: tuple[str, ...] = ()
        for block in blocks:
            for i, h in enumerate(block.headings):
                if previous[: i + 1] != block.headings[: i + 1]:
                    content.append(h)
            content.append(block.text)
            previous = block.headings
        doc = DocumentV1.model_validate(
            dict(
                schema_version=manifest.contract_version,
                id=key,
                content="\n\n".join(content),
                source=source,
                metadata=dict(document=file, title=title, language=language),
            )
        )
        docs.append(doc)
        rows.extend(chunks(doc, blocks, manifest.preprocessing))
    if len({c.id for c in rows}) != len(rows):
        raise ValueError("Duplicate chunk IDs")
    return docs, rows


def export(root: Path) -> None:
    """Write the prepared document, JSON and JSONL passage artifacts."""
    docs, rows = process(root)
    paths = load(root).processed
    (root / "processed").mkdir(exist_ok=True)
    exports: list[tuple[str, Sequence[DocumentV1 | ChunkV1]]] = [
        (paths.documents, docs),
        (paths.chunks, rows),
    ]
    for path, items in exports:
        data = [item.model_dump(exclude_none=True) for item in items]
        (root / path).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    (root / paths.chunks_jsonl).write_text(
        "".join(c.model_dump_json(exclude_none=True) + "\n" for c in rows),
        encoding="utf-8",
    )
    print(f"Exported {len(docs)} documents and {len(rows)} chunks")
