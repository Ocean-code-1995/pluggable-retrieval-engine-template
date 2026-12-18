"""Exercise strict wire validation independently of the engine package."""

import pytest
from pydantic import ValidationError
from retrieval_contracts.v1 import ChunkV1


def test_schema() -> None:
    """Verify that published contracts expose a usable JSON schema."""
    data = dict(
        schema_version="1.0",
        document_id="d",
        page_content=" text ",
        source=dict(connector="x", external_id="s"),
        metadata={"sku": 3},
    )
    c = ChunkV1.model_validate(data)
    assert ChunkV1.model_validate_json(c.model_dump_json()) == c
    for patch in [
        {"unknown": None},
        {"page_content": " "},
        {"schema_version": "2.0"},
        {"metadata": {"header_hierarchy": [{"level": 0, "text": "Title"}]}},
    ]:
        with pytest.raises(ValidationError):
            assert isinstance(patch, dict)
            ChunkV1.model_validate(data | patch)
