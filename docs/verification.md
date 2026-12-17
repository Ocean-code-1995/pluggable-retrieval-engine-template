# Verification guide

## Check a new checkout

Run these commands from the project root with Python 3.12 and uv. The default checks use local fixtures and require loopback sockets for the MCP transport tests.

| Command | What it verifies |
|---|---|
| `make setup` | Resolve the locked workspace and install the development and example dependencies |
| `make demo` | Ingest and retrieve synthetic records in a single process |
| `make ci` | Lint, formatting, type checks, tests, schema drift and local smoke evaluation |
| `make dataset-validate` | Verify synthetic Word documents, prepared files and relevance judgments together |
| `make theory-check` | Compare the handbook calculations with the scoring implementation and regenerate diagrams in memory |
| `make build` | Build the engine and contracts as separate wheels and source archives |

The [CI workflow](../.github/workflows/ci.yml) also checks installation from built wheels and tests Qdrant persistence across a server restart. [Model checks](operations.md#embeddings) require additional environments. Use [the benchmark suite](benchmarks.md) to compare ranking strategies.

## Model smoke checks

Both pinned models ran locally on CPU in separate environments. The tiny evaluation has three passages, three answerable queries and one unrelated query. At K=2 each profile achieved recall 1.0, precision 0.5, MRR 1.0 and nDCG 1.0. Only the local hashing profile with a minimum score abstained on the unrelated query. These fixtures test plumbing and scoring. They cannot establish production quality or justify a global threshold.

| Profile | Scoring check | Answerable queries ranked first |
|---|---|---|
| BGE-M3 hybrid | Native local Qdrant dense and sparse scores matched Python reference values | 3/3 |
| VAGO MoEdernColBERT | Native local Qdrant MaxSim matched sums of per-token maximum cosine scores | 3/3 |

VAGO emitted a tokenizer warning about punctuation outside its single-token skip list. BGE emitted a dependency deprecation warning. Keep the locked environments separate and rerun checks before upgrades.

## Northstar reference benchmark

Ran [Northstar 1.0.0](../examples/datasets/northstar/README.md) with the in-memory index on an Apple Silicon CPU, K=2. The 40 questions include English, German, cross-language and filtered searches. Ranking scores cover the 37 answerable questions. Each has one relevant passage. The three unsupported questions are scored separately. All three profiles used fingerprint `1214bf8849ea3e7a0fd793f6f888b4d44775e6c3b427089fbc102a57bd1b1f32`.

| Profile | Relevant in top two | Precision@2 | MRR@2 | nDCG@2 | Correct abstentions | p50 / p95 (ms) | Chunks/s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Local hashing | 27/37 | 0.365 | 0.676 | 0.690 | 0/3 | 0.85 / 0.89 | 31,144 |
| BGE-M3 hybrid | 37/37 | 0.500 | 0.946 | 0.960 | 0/3 | 117 / 140 | 13.9 |
| VAGO multivector | 37/37 | 0.500 | 1.000 | 1.000 | 0/3 | 339 / 350 | 19.0 |

These are single runs on short synthetic passages using the supplied profiles and CPU overrides for the neural models. Timings include in-memory scoring and exclude model loading. Reproduce with `make benchmark DATASET=northstar PROFILE=configurations/local.yaml` or the neural profiles described in [operations](operations.md). Every profile returned a hit for each unsupported question. Calibrate abstention separately before relying on evidence in an agent. The exercise measures retrieval only.

## Multi-model comparison

The [suite results](../README.md#retrieval-benchmarks) use a deeper candidate pool than the K=2 smoke checks above. This changes reciprocal rank fusion. The full comparison used exhaustive in-memory scoring. Separate live smoke checks ingested five Northstar passages with the pinned models and returned the expected annual-leave passage first in embedded Qdrant for BGE triple, mixed triple in both layouts and mixed dense plus VAGO in a shared collection. These checks cover integration only.

## Deployment checks

- Verify endpoint authentication, TLS termination, issuer settings, source grants and replica behavior. Check remote and hosted model identity and tokenizer limits with approved synthetic inputs.
- Evaluate coverage, unsupported questions, latency, throughput and storage on a representative corpus. Set rejection thresholds per profile.
- Use one writer. Administrative scans, navigation and rebuilds can load the corpus into memory. Test capacity and rollback before deploying.
- Review code, model and distribution licenses. Choose a license for your project before publishing.
