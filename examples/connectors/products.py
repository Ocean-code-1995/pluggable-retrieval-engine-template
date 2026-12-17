import json
from pathlib import Path

from retrieval_contracts.v1 import ChunkV1

for product in json.loads(
    (Path(__file__).parents[1] / "data/products.json").read_text()
):
    key = product["sku"]
    print(
        ChunkV1(
            schema_version="1.0",
            id=key,
            document_id=key,
            source=dict(connector="products", external_id=key),
            page_content=product["description"],
            metadata=dict(category=product["category"]),
        ).model_dump_json(exclude_none=True)
    )
