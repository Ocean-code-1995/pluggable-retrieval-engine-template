# Pluggable retrieval engine template

Clone this Python template to build a searchable knowledge base for an application, a generator or an AI agent. Bring your own data connector, choose an embedding model and storage backend, and return ranked passages with source references. Your application decides how to use the evidence.

Start with Python 3.12, uv and GNU Make. The default demo uses deterministic word hashing and in-memory storage. It needs no credentials, model download, database server or GPU. All bundled documents and judgments are synthetic.

[Quickstart](#quickstart-with-make) · [Customize a clone](#adapt-the-template) · [API reference](docs/api.md) · [Retrieval mathematics](docs/theory/README.md) · [Benchmarks](#retrieval-benchmarks)

## Architecture

```mermaid
flowchart TB
    subgraph Inputs["Prepare knowledge"]
        Source["Documents or product records"] --> Producer["External processor or connector"]
        Producer --> Contract["Versioned Pydantic contracts"]
    end
    subgraph Access["Choose an interface"]
        Agent["Agent clients"] --> MCP["Read-only MCP gateway"]
        MCP --> SDK["Python HTTP SDK"]
        SDK --> REST["FastAPI and scoped grants"]
        Local["CLI or Python library"]
    end
    subgraph Engine["Retrieval engine"]
        Write["Validate, split documents and upsert"]
        Query["Scope, filter and rank"]
        Encode["Embedding adapters"]
        Index[("Memory or Qdrant")]
        Rank["Single ranking or rank fusion"]
        Output["Citations and budgeted context"]
        Write -->|passages| Encode
        Query -->|query| Encode
        Encode -->|vectors| Index
        Index -->|candidate lists| Rank
        Rank --> Output
    end
    Contract -->|JSON or JSONL| Local
    Contract -->|JSON batches| REST
    Local --> Write
    REST --> Write
    REST --> Query
    Local --> Query
    Output --> Consumer["Application, generator or agent"]
```

The diagram follows indexed text search. Metadata lookup and document navigation read the index directly. The MCP gateway exposes only read tools. Data producers use the write API, CLI or library. See [module boundaries and retriever composition](docs/architecture/overview.md).

## Feature guide

| Area | Included capabilities |
|---|---|
| [Data contracts](docs/contracts/README.md) | Independently packaged Pydantic models, exported JSON Schemas, source namespaces, revisions, metadata and stable passage IDs |
| [Ingestion](docs/ingestion/README.md) | Prepared chunks, paragraph or whole-document splitting, product mapping, JSON arrays, streaming JSONL, dry runs, invalid-record quarantine, incremental upserts, deletion and conditional replacement in memory |
| [Embeddings](docs/operations.md#embeddings) | Local hashing, BGE-M3, VAGO ColBERT, separate model processes, remote inference and hosted dense APIs |
| [Storage](docs/operations.md#storage) | In-memory, disk-backed or server Qdrant, named vectors, separate or shared collections and schema fingerprints |
| [Ranking](docs/theory/README.md) | Dense cosine, learned sparse dot products, token MaxSim, hybrid retrieval, equal or weighted RRF, candidate depth, score thresholds and a Python reranking extension |
| [Retrieval and generation](docs/api.md) | Source restrictions, equality filters, metadata search, signed pagination, ranked citations, and plain-text or Markdown context within a budget |
| [Clients](docs/api.md) | Local Python engine, CLI, REST with OpenAPI, synchronous and asynchronous Python SDKs |
| [Agents](docs/agents.md) | Seven read-only knowledge tools, capability discovery, source browsing, citation checks, neighboring passages, document metadata and sections over Streamable HTTP or stdio |
| [Operations](docs/operations.md) | Typed YAML and environment settings, mounted secrets, scoped access, Docker Compose, health checks, request IDs, metrics, duplicate preview and removal, staged rebuilds and rollback |
| [Evaluation](docs/benchmarks.md) | Synthetic English and German datasets, BM25 baseline, 12 retrieval combinations, relevance and abstention metrics, resource measurements, replay and HTML, CSV, Markdown and JSON reports |
| [Development](CONTRIBUTING.md) | Modular Make targets, import-boundary tests, schema checks, CI, packaging and an executable [math handbook](docs/theory/README.md) |

The [project skills](AGENTS.md#project-skills) guide coding agents through Git, architecture, documentation and retrieval changes. See [local hooks and CI](CONTRIBUTING.md#git-and-agent-workflows) and the [editable retrieval diagram](docs/architecture/overview.md#three-signal-retrieval).

## Quickstart with Make

Run from the repository root with GNU Make and uv. The default setup includes development tools, SDK, API, MCP, Qdrant and HTTP embedding clients. Local neural model dependencies are optional.

```sh
make help
make setup
make demo
make test
```

For separate CLI commands, `make ingest` and `make search` share a disk-backed index under `storage/qdrant`. Other retrieval commands default to the local in-memory profile.

```sh
make ingest DATA=examples/data/chunks.jsonl
make search QUERY="library hours"
make validate DATA=examples/data/documents.json KIND=documents
```

Use `make serve` for the local API. See [model environments](docs/operations.md#embeddings), [MCP configuration](docs/agents.md) and [contributor commands](CONTRIBUTING.md). Use the uv commands below if Make is unavailable.

## Follow a Word paragraph to an agent citation

Open the [Northstar handbook](examples/datasets/northstar/documents/employee_handbook.docx) at Annual Leave. Find its first paragraph in the third [JSON record](examples/datasets/northstar/processed/chunks.json), then compare the [REST result](examples/datasets/northstar/expected/retrieval_results.json) with [agent evidence](examples/datasets/northstar/expected/agent_evidence.json).

```sh
make dataset-validate
make dataset-demo
make benchmark DATASET=northstar
```

[Northstar](examples/datasets/northstar/README.md) contains five synthetic Word files in English and German, 81 passages and 40 judged questions. Follow the [walkthrough](docs/tutorials/from-word-to-retrieval.md) or [create a dataset](docs/tutorials/creating-a-dataset.md). The optional examples dependency group is included in Make setup. The engine and contracts install independently of Word tooling.

## Run a search with uv

```sh
uv sync --locked --extra local
uv run --no-sync retrieval-engine --profile configurations/local.yaml demo examples/data/chunks.json 'library hours'
```

The first hit should be `c0` from the library guide. Memory lasts for one process. For an interactive session, keep the API running in one terminal.

```sh
uv sync --locked --extra api --extra sdk
uv run --no-sync retrieval-engine --profile configurations/local.yaml serve
```

In another terminal, validate and upsert three prepared chunks, then search them.

```sh
uv run --no-sync python examples/ingest.py
curl -s http://127.0.0.1:8000/v1/retrieve -H 'Content-Type: application/json' -d '{"query":"library hours","top_k":1}'
uv run --no-sync python examples/replace.py
```

Explore [OpenAPI](http://127.0.0.1:8000/docs) on the running instance. The unauthenticated demo is for trusted loopback use only. Configure grants before attaching an agent, reverse proxy or shared network.

## Adapt the template

1. Clone the repository, give your project a name and run the demo before changing the defaults.
2. Copy a [configuration profile](configurations/) and choose a new storage path or collection for your corpus. Supply credentials through the environment or mounted secrets.
3. Map your source into the shared contracts. Validate a small sample with `make validate DATA=data/sample.jsonl PROFILE=configurations/local.yaml`. Keep private inputs under the ignored `data/` directory.
4. Choose a client, configure access and evaluate queries with known answers before exposing the service. Replace the sample judgments with your own evaluation set.


| Goal | Start here |
|---|---|
| Feed prepared paragraphs from a processor | [Versioned contracts](docs/contracts/README.md) and [ingestion](docs/ingestion/README.md) |
| Connect a product catalog | [Product mapper](examples/connectors/products.py) |
| Run inside Python or format generator input | [Library example](examples/library.py) |
| Configure embeddings and persistent storage | [Profiles and operations](docs/operations.md) |
| Connect multiple agents | [MCP guide](docs/agents.md) and [Python tools](examples/agents/python_tools.py) |
| Extend a protocol or retriever | [Architecture](docs/architecture/overview.md) and [decisions](docs/decisions/README.md) |
| Verify a fork | [Contributing](CONTRIBUTING.md), [review checklist](CONTRIBUTING.md#review-checklist) and [verification guide](docs/verification.md) |

Use synthetic data for smoke tests. Evaluate the intended corpus before choosing a model, score cutoff or deployment size.

## Retrieval benchmarks

For an agent that reads **three passages**, [BGE-M3 dense and sparse plus VAGO multivectors](configurations/mixed.yaml) recovered every labeled passage on Northstar Advanced. For a **single model**, [VAGO](configurations/vago.yaml) put a relevant passage first on 175 of 180 answerable questions. Adding [BGE dense](configurations/mixed_dense.yaml) preserved that first-hit count and gave the highest nDCG@10, which rewards putting all relevant evidence near the top.

These are synthetic CPU results. [Northstar](examples/datasets/northstar/README.md) has 81 passages and 37 answerable questions. [Advanced](examples/datasets/northstar_advanced/generate.py) has 1,000 short passages and 180 answerable questions, including 60 cross-language searches and 40 requiring both document versions. Recall averages the fraction of relevant passages found per question. A question with two relevant passages can score at most 50% at rank one.

| Run | Retrieval signals | Northstar recall@1 | Advanced recall@1 | Advanced recall@3 | Advanced recall@5 | Advanced nDCG@10 |
|---|---|---:|---:|---:|---:|---:|
| 01 | BGE dense | 97.3% | 80.3% | 98.1% | 98.9% | 0.9585 |
| 02 | BGE sparse | 78.4% | 30.6% | 57.8% | 75.0% | 0.6232 |
| 03 | BGE multivector | 97.3% | 84.2% | 97.2% | 98.6% | 0.9688 |
| 04 | BGE dense + sparse | 83.8% | 79.4% | 96.4% | 99.4% | 0.9560 |
| 05 | BGE dense + multivector | 97.3% | 82.2% | 98.3% | 99.4% | 0.9681 |
| 06 | BGE sparse + multivector | 81.1% | 80.6% | 94.7% | 98.6% | 0.9564 |
| 07 | BGE dense + sparse + multivector | 89.2% | 82.8% | 98.3% | 100.0% | 0.9712 |
| 08 | VAGO multivector | 100.0% | 86.1% | 97.5% | 97.8% | 0.9775 |
| 09 | BGE dense + VAGO | 100.0% | 86.1% | 98.9% | 98.9% | 0.9863 |
| 10 | BGE sparse + VAGO | 83.8% | 78.9% | 98.3% | 99.4% | 0.9552 |
| 11 | BGE dense + sparse + VAGO | 91.9% | 85.0% | 100.0% | 100.0% | 0.9820 |
| 12 | BM25 | 75.7% | 43.9% | 69.2% | 93.1% | 0.7363 |

**Abstention remains unsolved.** Every configuration returned a hit on all 23 unsupported questions across the two sets. An agent should check whether the evidence supports an answer. Calibrate rejection on held-out examples before relying on scores.

The [12 experiments](evaluation/suites/embedding_comparison.yaml) used exact in-memory scoring, up to 20 candidates per signal and equal-weight reciprocal rank fusion with constant 60. Each neural model encoded the corpus and questions once. The suite reused those rankings across combinations. These measurements cover the individual workers on an Apple Silicon CPU. Mixed-model service latency and networked Qdrant performance remain unmeasured.

| Advanced worker | Load | Build index | Median query | p95 query | Peak process memory |
|---|---:|---:|---:|---:|---:|
| BGE-M3 with all three outputs | 3.32 s | 27.17 s | 98.0 ms | 103.9 ms | 2.07 GiB |
| VAGO multivector | 2.99 s | 41.34 s | 88.4 ms | 93.0 ms | 1.05 GiB |

See [benchmark instructions and configuration](docs/benchmarks.md) to reproduce the runs, change weights, or compare the shared and separate Qdrant layouts.
