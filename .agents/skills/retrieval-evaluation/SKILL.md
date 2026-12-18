---
name: retrieval-evaluation
description: Plan, run and interpret synthetic retrieval experiments, performance comparisons and regression checks.
---

# Retrieval Evaluation

Use the [benchmark guide](../../../docs/benchmarks.md). Freeze the corpus fingerprint, judgments, profile revisions, filters, depth, weights and cutoff. State which hypothesis a comparison tests. Use `make benchmark` for a local smoke check. Use the full suite only when model execution is in scope.

Report precision, recall, MRR and nDCG on answerable queries. Show abstention and unsupported counts separately. Inspect per-question misses by language, revision and category. Avoid tuning on the held-out comparison set.

Separate model loading, indexing and live scoring from saved-rank replay. Give device, timing units, percentile, throughput and peak resource usage. Do not add worker medians to infer service latency. Use the [report template](../../../docs/templates/benchmark-report.md) and keep raw measurements in ignored storage.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Type metric inputs and report structures. Document cutoff conventions, units, unsupported queries and reproducibility conditions.
