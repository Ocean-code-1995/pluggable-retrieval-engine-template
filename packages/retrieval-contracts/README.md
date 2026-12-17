# retrieval-contracts

The 1.0.0 distribution exposes wire version "1.0" through `retrieval_contracts.v1`. Pydantic v2 is the only direct runtime dependency. Producers can validate a record with `ChunkV1.model_validate_json(payload)`. Consumers can read ranked evidence with `RetrievalResultV1.model_validate_json(response)`. Load bundled schemas with `importlib.resources.files("retrieval_contracts").joinpath("schemas/v1/chunk.schema.json")`.

Build independently with `uv build packages/retrieval-contracts` from the workspace. Install the wheel in the producer and consumer environments. No engine settings are needed.
