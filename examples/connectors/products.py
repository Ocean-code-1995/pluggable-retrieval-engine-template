"""Convert synthetic product records into versioned ingestion passages."""

import json
from pathlib import Path

from retrieval_contracts.v1 import ChunkMetadataV1, ChunkV1, SourceV1

for product in json.loads(
    (Path(__file__).parents[1] / "data/products.json").read_text()
):
    key = product["sku"]
    print(
        ChunkV1(
            schema_version="1.0",
            id=key,
            document_id=key,
            source=SourceV1(connector="products", external_id=key),
            page_content=product["description"],
            metadata=ChunkMetadataV1(category=product["category"]),
        ).model_dump_json(exclude_none=True)
    )
