"""Stream file-backed connectors into the ingestion workflow."""

import json
from collections.abc import Iterator
from pathlib import Path

from retrieval_contracts.v1 import ChunkV1, DocumentV1

from ...domain.documents.chunk import Chunk
from ...domain.documents.document import paragraphs
from ...ports.sources.documents import Chunker
from ..mappers.canonical import to_chunk, to_document
from ..mappers.legacy import legacy


def records(
    path: str | Path,
    kind: str = "chunks",
    errors: list[dict[str, str | int]] | None = None,
    *,
    splitter: Chunker | None = None,
) -> Iterator[Chunk]:
    """Yield validated JSON or JSONL passages, optionally collecting row errors."""
    with Path(path).open(encoding="utf8") as stream:
        lines = str(path).endswith(".jsonl")
        data = stream if lines else json.load(stream)
        if not lines and not isinstance(data, list):
            raise ValueError("expected_array")
        for n, item in enumerate(data, 1):
            try:
                obj = json.loads(item) if lines else item
                if kind == "documents":
                    doc = to_document(DocumentV1.model_validate(obj))
                    yield from doc.chunks(splitter or paragraphs)
                elif kind == "legacy":
                    if not isinstance(obj, dict) or "schema_version" in obj:
                        raise ValueError("versioned_record")
                    yield to_chunk(legacy(obj))
                else:
                    yield to_chunk(ChunkV1.model_validate(obj))
            except Exception as exc:
                loc = exc.errors()[0]["loc"] if hasattr(exc, "errors") else ()
                error: dict[str, str | int] = {
                    "record": n,
                    "field": ".".join(map(str, loc)),
                    "code": "invalid_record",
                }
                if errors is None:
                    raise ValueError(error) from None
                errors.append(error)
