---
name: data-contracts
description: Design ingestion connectors, versioned Pydantic wire models, JSON schemas and evidence contracts.
---

# Data Contracts

Start from [wire contracts](../../../docs/contracts/README.md). Map inputs at the producer boundary. Use trusted connector namespaces, stable IDs, opaque revisions and ordered positions. Preserve heading paths and paragraph boundaries. Keep rich document parsing and provider tokenization outside the contracts wheel.

Test missing fields, conflicting IDs, oversized chunks, replay and replacement on supported storage. Distinguish incremental upsert from removing absent records. Check strict readers before changing fields and define an explicit version transition for breaking changes.

Run `make schemas` when models change, inspect the schema diff and run `make schemas-check`, `make test-unit` and `make dataset-validate`. Verify affected SDK, API and tool mappings using synthetic records.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Document provenance, identity and optional fields. Compare generated JSON Schema and OpenAPI output after changes to docstrings or annotations.
