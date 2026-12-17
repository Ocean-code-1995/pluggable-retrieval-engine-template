import pytest
from pydantic import ValidationError
from retrieval_contracts.v1 import ChunkV1


def test_schema():
    data = dict(
        schema_version="1.0",
        document_id="d",
        page_content=" text ",
        source=dict(connector="x", external_id="s"),
        metadata={"sku": 3},
    )
    c = ChunkV1(**data)
    assert ChunkV1.model_validate_json(c.model_dump_json()) == c
    for patch in [
        {"unknown": None},
        {"page_content": " "},
        {"schema_version": "2.0"},
        {"metadata": {"header_hierarchy": [{"level": 0, "text": "Title"}]}},
    ]:
        with pytest.raises(ValidationError):
            ChunkV1(**(data | patch))
