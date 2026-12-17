# Retrieval API and clients

Use [the Python engine](../examples/library.py) for trusted in-process calls. The HTTP SDK works against a running API. The [MCP gateway](agents.md) delegates read operations through that SDK. The engine retrieves evidence and leaves answer generation to the caller.

## Try a request

Start `make serve` in one terminal. In another, run `.venv/bin/python examples/ingest.py` from the repository root, then run this example in the same environment.

```python
from retrieval_engine.sdk import RetrievalClient

with RetrievalClient() as client:
    result = client.retrieve("library hours", top_k=1)
    for hit in result.hits:
        print(hit.chunk_id, hit.citation_id, hit.content)
```

Use `AsyncRetrievalClient` with `async with` and await the methods for concurrent applications. Both clients support `info`, `ingest`, `retrieve`, `read` for named knowledge tools, `upload` and lower-level `request`. Supply `base_url` and `token` for a configured server. See [SDK code](../src/retrieval_engine/sdk/) and the [interactive schema](http://127.0.0.1:8000/docs).

## Route catalog

| Method and path | Behavior |
|---|---|
| `GET /`, `GET /health/live`, `GET /health/ready` | Liveness and readiness probes |
| `GET /v1/info`, `GET /info` | Strategy, representations, available tools, caller scopes, replacement support and maximum result count |
| `POST /v1/ingestions/validate` | Validate a chunk batch and check embedding inputs without writing points |
| `POST /v1/documents` | Split documents and upsert the resulting passages |
| `POST /v1/chunks` | Upsert prepared passages with stable IDs |
| `PUT /v1/documents/{id}/chunks` | Replace a complete revision where supported, using If-Match for updates |
| `DELETE /v1/documents/{id}`, `DELETE /v1/chunks/{id}` | Delete a document or passage within the specified source |
| `POST /v1/retrieve` | Return ranked hits with provenance, citation IDs and optional scores |
| `POST /v1/context` | Pack distinct passage text and citation labels into a plain-text or Markdown budget |
| `POST /v1/search/metadata` | Filter passages without embedding the query |
| `GET /v1/knowledge-sources` | List accessible sources |
| `GET /v1/chunks/{id}` | Resolve a passage, optionally checking revision and citation ID |
| `GET /v1/chunks/{id}/neighbors` | Fetch up to two adjacent passages on each side within a revision |
| `GET /v1/documents/{id}/metadata`, `GET /v1/documents/{id}/sections` | Read document properties or browse headings |
| `GET /v1/admin/indexes/{id}/stats` | Inspect counts and process metrics |
| `POST /v1/admin/indexes/{id}/dedup-preview`, `POST /v1/admin/indexes/{id}/dedup-apply` | Preview duplicate IDs or remove duplicates |
| `POST /v1/admin/indexes/{id}/rebuild`, `POST /v1/admin/indexes/{id}/rollback` | Build from a configured snapshot or switch to the backup |
| `POST /upload`, `POST /retrieve` | Accept [unversioned JSON](#unversioned-json) |

Use the [wire contracts](contracts/README.md) for request bodies and [ingestion guide](ingestion/README.md) for batch limits and conditional writes. See [operations](operations.md#administration) before enabling admin routes. Replacement requires the memory adapter. Separate mixed-model indexes do not support administration.

## Query and evidence

```json
{"query":"library hours","top_k":3,"source_id":"library","filters":{"language":"en"}}
```

Source restrictions apply in addition to the configured equality filters. Use `source_id` for direct document and passage lookups. Pass a returned `next_cursor` as `cursor` on the same listing request. Cursors are signed and scoped to the caller and results. Restart pagination if the result set changes.

An empty hit list is a valid response. Keep `source_id`, `chunk_id` and `citation_id` together for evidence checks. The [context builder](../src/retrieval_engine/strategies/context/builder.py) skips passages that exceed the remaining budget and marks truncation. HTTP uses UTF-8 bytes. The local builder also accepts a custom counting function.

## Unversioned JSON

For simple imports, send `{"docs":[{"page_content":"Reader cards are free.","metadata":{}}],"ids":["card-1"]}` to `POST /upload`. The optional ID list must align with the documents. The mapper validates each record and assigns the source namespace `legacy`. Provide stable IDs for updates. Content-derived IDs can change when the text changes. Identical retries report zero insertions.

Send `{"query":"reader cards","k":3,"filt":{},"similarity_scores":true}` to `POST /retrieve` for a `docs` response. Use the versioned endpoints for explicit source selection, full provenance and citation checks.
