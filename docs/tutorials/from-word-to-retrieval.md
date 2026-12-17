# From a Word paragraph to a citation

Start at the repository root. Run `make setup` to install the development and example dependencies. Use a clean shell without deployment overrides. Everything in this tutorial runs locally with the default profile.

## 1. Find the original passage

Open the [handbook](../../examples/datasets/northstar/documents/employee_handbook.docx) and read the first paragraph under **Employment Conditions → Annual Leave**.

> All full-time employees are entitled to 30 days of paid annual leave per calendar year.

The next paragraph gives the deadline to submit a request. Keeping the two paragraphs separate lets the engine answer a question about entitlement without also quoting a submission procedure.

## 2. Compare the records

Check the whole [extracted document](../../examples/datasets/northstar/processed/documents.json) first. Then open [line 3 of the JSONL file](../../examples/datasets/northstar/processed/chunks.jsonl#L3) or the third record in [the JSON array](../../examples/datasets/northstar/processed/chunks.json).

| What you see in Word | What the processor writes |
|---|---|
| Employee Handbook | metadata.title and document_id `employee-handbook` |
| Two nested headings | metadata.header_hierarchy with levels 1 and 2 |
| First paragraph under Annual Leave | metadata.text_body contains the original paragraph |
| Headings followed by body | page_content contains all three lines once |
| Third passage in the document | metadata.chunk_index is 2 |
| Source document | source.uri resolves relative to the dataset root |

The [reference processor](../../examples/preprocessing/chunk_paragraphs.py) applies the same Unicode word counting rule as the local hashing encoder. This passage uses 20 of the 48 words allowed, including its headings. The deliberately small budget makes one split easy to inspect. On page three, **Course approval** exceeds the budget. Its two records keep both headings and consecutive positions. The shared [splitter](../../examples/connectors/paragraphs.py) tries sentence breaks before words and can split an individual token if the injected counter requires it.

Table rows become separate passages with column names. A list item becomes one passage when it fits. Word pagination depends on fonts and layout, so the processor records the heading path and omits page numbers. The target model still checks its own tokenizer before encoding.

## 3. Reproduce the inputs

The inputs are ready to use. The first command below overwrites the synthetic Word documents from the editable [outlines](../../examples/datasets/northstar/source). Skip it to keep manual Word edits. Processing rewrites the three prepared files. Validation reads the Word files again and compares the resulting records, positions, identities, JSON formats and relevance judgments.

```sh
make dataset-generate
make dataset-process
make dataset-validate
```

## 4. Search the example

```sh
make dataset-demo
```

The demo sends 81 chunks through the HTTP API using an in-process SDK client and a temporary memory index. It asks “How many days of paid annual leave do full-time employees receive?” and prints the ranked response and the result of the same search through the shared Python agent tool.

Inspect the [REST response](../../examples/datasets/northstar/expected/retrieval_results.json) beside the [agent response](../../examples/datasets/northstar/expected/agent_evidence.json). The first includes the cosine score and full metadata. The second keeps the passage, heading path, source and citation. The citation IDs agree. Request IDs vary and the saved examples use fixed placeholders.

For a real MCP client, run `uv run --no-sync pytest -q tests/integration/test_mcp.py -k reference_evidence`. This starts a loopback API and a stdio gateway, calls search_knowledge and compares the structured result to the same agent fixture. See [agent setup](../agents.md) for a shared deployment.

## 5. Try another query

```sh
make ingest DATASET=northstar
make search QUERY="Wie viele Messwerte speichert der Atlas Mini?"
```

These two commands share the persistent disk profile. Look for 8.000 Messwerte in the [German catalog](../../examples/datasets/northstar/documents/product_catalog.docx). Use a dedicated index if other datasets already occupy your disk profile.

## 6. Compare profiles

```sh
make benchmark DATASET=northstar
make setup EMBEDDING=bge
make benchmark DATASET=northstar PROFILE=configurations/bge.yaml
```

For VAGO follow the [review and installation steps](../operations.md#embeddings) before running `make benchmark DATASET=northstar PROFILE=configurations/vago.yaml`. The benchmark creates a fresh memory index for each invocation. Compare scores only on matching dataset fingerprints and K. See the [measured results](../verification.md#northstar-reference-benchmark) for the limits of these fixtures.
