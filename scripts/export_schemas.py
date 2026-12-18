"""Publish deterministic JSON Schemas from the v1 wire models."""

import argparse
import json
from pathlib import Path

import retrieval_contracts.v1 as models
from pydantic import BaseModel

root = Path(__file__).resolve().parents[1] / "packages/retrieval-contracts/schemas/v1"
parser = argparse.ArgumentParser()
parser.add_argument(
    "--check",
    action="store_true",
    help="Report missing, changed and obsolete schemas without writing",
)
check = parser.parse_args().check
expected = {}
for name, model in vars(models).items():
    if (
        isinstance(model, type)
        and issubclass(model, BaseModel)
        and (name.endswith("V1") or name.endswith("Request") or name == "PageInput")
    ):
        stem = {
            "DocumentV1": "document",
            "ChunkV1": "chunk",
            "IngestChunksRequest": "ingestion",
            "RetrievalResultV1": "retrieval_result",
        }.get(name, name)
        expected[root / f"{stem}.schema.json"] = (
            json.dumps(model.model_json_schema(), indent=2, sort_keys=True) + "\n"
        )

if check:
    drift = set(root.glob("*.schema.json")) - expected.keys()
    drift.update(
        path
        for path, text in expected.items()
        if not path.is_file() or path.read_text() != text
    )
    if drift:
        raise SystemExit(
            "Schema drift in " + ", ".join(sorted(path.name for path in drift))
        )
else:
    root.mkdir(parents=True, exist_ok=True)
    for path, text in expected.items():
        path.write_text(text)
