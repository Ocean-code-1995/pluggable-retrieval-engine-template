# Ingestion

See [From a Word paragraph to a citation](../tutorials/from-word-to-retrieval.md) for a complete worked example.

See the [producer example](../../examples/connectors/paragraphs.py) for paragraph preservation and fallback splitting with an injected token counter.

Keep Word and PDF parsing in the producer. Extract and clean text, identify nested headings, then preserve individual paragraphs, tables and lists where practical. Include the heading path once in page_content and optionally retain text_body separately. Count prefixes and special tokens with the active model tokenizer. If a paragraph exceeds the budget, split it at sentence boundaries, then at token boundaries for a single oversized sentence. Fail if headings exhaust the budget. Record heading path, chunk_index, tokenizer, chunking_version and any overlap.

Prepared chunks pass through unchanged. The engine rejects oversize input. Set RETRIEVAL__INGESTION__SPLITTER=whole to preserve a complete document. By default the documents path splits on blank lines and rejects oversized paragraphs. Use the processor for rich layouts and fallback splitting. An upstream n_tokens is informational.

```sh
uv run --no-sync python examples/connectors/products.py > /tmp/products.jsonl
uv run --no-sync retrieval-engine validate /tmp/products.jsonl
uv run --no-sync retrieval-engine validate examples/data/documents.json --kind documents
uv run --no-sync retrieval-engine validate examples/data/legacy_chunks.json --kind legacy
```

JSON arrays load in memory. JSONL streams in batches. The CLI stops on the first invalid record by default. With `--quarantine` it skips malformed records, prints positions and field paths and exits with status 2. Earlier printed batches may have committed. Encoder or storage errors stop processing. Dry runs skip point writes but may initialize an index and call a billable embedding service.

Send at most 500 chunks per HTTP batch. Validate with `POST /v1/ingestions/validate`, then upsert through `POST /v1/chunks`. Replaying an identical record leaves it unchanged. One ID cannot move between documents within a source. Conflicting duplicates fail. Setting ingestion.deduplication to false also rejects repeated identical IDs in one batch. Retry an interrupted write using the same stable IDs. Upsert does not remove omitted chunks.

For a new whole revision use [conditional replacement](../../examples/replace.py). Send a complete document under one connector and new revision, with the previous opaque revision as If-Match. Omit the header only for initial creation. An identical retry is safe. Stale or unsupported replacements return 409. Only the single-process memory adapter advertises this guarantee. For Qdrant use a separately staged snapshot when records must disappear together.
