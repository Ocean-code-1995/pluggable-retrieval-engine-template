import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from pydantic import ValidationError
from retrieval_contracts.v1 import ChunkV1


def test_schema_and_settings(monkeypatch, rows):
    schema = json.loads(
        Path("packages/retrieval-contracts/schemas/v1/chunk.schema.json").read_text()
    )
    validator = Draft202012Validator(schema)
    monkeypatch.setenv("RETRIEVAL__BAD", "invalid")
    monkeypatch.setenv("MCP__BAD", "invalid")
    assert ChunkV1.model_json_schema() == schema
    row = rows[0]
    validator.validate(row)
    assert ChunkV1.model_validate(row).id == "c0"
    for patch in (
        {"schema_version": "2.0"},
        {"page_content": " "},
        {"metadata": {"chunk_index": -1}},
        {"unknown": 1},
    ):
        assert not validator.is_valid(row | patch)
        with pytest.raises(ValidationError):
            ChunkV1.model_validate(row | patch)
