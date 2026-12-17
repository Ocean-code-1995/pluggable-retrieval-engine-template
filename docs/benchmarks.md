# Retrieval experiments

## Reproduce the comparison

Run from the checkout root. Install each model in its own environment because the Transformers versions differ. The exact scorer uses NumPy. The worker resource measurements require a Unix-like host.

```sh
make setup
make setup EMBEDDING=bge
make setup EMBEDDING=vago
make dataset-validate
make benchmark EMBEDDING=bge STRATEGY=dense DATASET=northstar
```

Review the pinned [VAGO model and code](../configurations/vago.yaml) and its license before enabling custom model code. Keep the opt-in scoped to a trusted checkout. The measured runs used cached model weights and four math library threads.

```sh
export RETRIEVAL__EMBEDDING__TRUST_REMOTE_CODE=true
export RETRIEVAL__EMBEDDING__DEVICE=cpu
export OMP_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4 TOKENIZERS_PARALLELISM=false
make benchmark-suite SUITE=embedding_comparison DATASET=northstar
make benchmark-suite SUITE=embedding_comparison DATASET=northstar_advanced
make benchmark-report
```

The single-profile smoke benchmark defaults to K=2 and uses the engine's memory index. For BGE, select dense, sparse, colbert or hybrid. The hybrid option follows the profile's representations. VAGO supplies multivectors only. For a BGE-only three-way smoke test use `make benchmark EMBEDDING=bge PROFILE=configurations/bge_triple.yaml` on the tiny default fixture. Exhaustive Python MaxSim in the smoke benchmark is slow on larger datasets.

The suite loads the pinned [BGE-M3](../configurations/bge.yaml) and VAGO models in separate, sequential processes. BGE produces its three outputs in the same forward pass per batch. Each worker scores every eligible chunk with cosine, sparse dot product or summed token MaxSim. Sparse and BM25 rankings exclude zero overlaps. BM25 uses casefolded Unicode words, k1 of 1.2 and b of 0.75. Metadata filters apply before the top-20 cutoff. Ties use the stable namespaced chunk key. Mixed runs combine component ranks directly, so no signal gets a second vote through an intermediate fused result.

The [advanced generator](../examples/datasets/northstar_advanced/generate.py) builds two revisions of each of 100 fictional equipment manuals with five facts per revision. Repeated wording, similar codes and version-specific answers create hard negatives. The generated examples are correlated and have short passages. Small differences may disappear on another corpus. The unsupported queries ask about a missing fact. No score threshold was applied. Returning a hit counts as a false positive for these queries, regardless of what an agent might ultimately answer.

## Read the artifacts

Each run prints its directory under `storage/benchmarks/`. Use `make benchmark-report RUN=storage/benchmarks/<run-id>` to recompute the report from saved rankings without model inference. Omit RUN to select the latest completed run.

- `manifest.json` records the suite, input fingerprint, worker specifications and resources. The fingerprint covers questions, judgments and ordered chunk citations.
- `comparison.csv`, `report.md` and `report.html` compare runs. `metrics.json` contains recall, precision, reciprocal rank and nDCG at 1, 3, 5 and 10 plus abstention results.
- `experiments/<id>/details.json` shows per-question results, missed IDs, language and category breakdowns, and fusion-only replay times.
- Worker JSON files retain the component rankings and query times. Latency includes query encoding and all scoring for that worker. Index time includes document encoding. Model load uses the local cache when available. CPU usage is process CPU time divided by wall time and may exceed 100%. Peak RSS covers the worker lifetime. Bytes per chunk estimates raw float32 values and sparse index/value pairs, excluding index overhead.

## Use the same combinations in the engine

| Run | Profile | Environment |
|---|---|---|
| 07 | [BGE triple](../configurations/bge_triple.yaml) | EMBEDDING=bge |
| 09 | [BGE dense and VAGO](../configurations/mixed_dense.yaml) | Both model environments, launch from .venv |
| 11 | [BGE dense, sparse and VAGO](../configurations/mixed.yaml) | Both model environments, launch from .venv |

With Qdrant running and the opt-in above, try `make demo PROFILE=configurations/mixed.yaml`. The same profiles work with the API. The mixed encoder starts long-lived local subprocesses on demand. A component owns each representation. Use disjoint mode names, matching revisions and one writer. VAGO's query limit is 32 tokens including the prefix. Either component failing stops the request.

The mixed profiles default to separate indexes. Collection suffixes identify each component. Startup scans both inventories and searches check candidate payloads for drift. Writes across collections are non-atomic. If they diverge, rebuild both from the same source into fresh collections. Separate mode disables administrative operations and conditional replacement. For one collection, set `RETRIEVAL__EMBEDDING__LAYOUT=shared` and ingest into a fresh index. The schema stores 1,024-dimensional BGE dense vectors alongside 128-dimensional VAGO token vectors and optional sparse weights. Changes to component specifications require reindexing.

To try weighted fusion, replace the search section of a three-signal profile with the example below. These illustrative weights were not used for the README comparison. The default candidate depth of zero follows the requested result count. A configured depth acts as a minimum before fusion.

```yaml
search:
  strategy: hybrid
  fusion: weighted_reciprocal_rank
  weights: {dense: 1.0, sparse: 0.5, multivector: 1.0}
  rank_constant: 60
  candidate_depth: 20
```

For experiments, copy the [suite](../evaluation/suites/embedding_comparison.yaml) under another name and add `weights: [1.0, 0.5, 1.0]` to experiment 11 in source order. Run with the new SUITE name. The score is the sum of each weight divided by the rank constant plus the one-based rank. Recalibrate any minimum score when changing signals or weights.
