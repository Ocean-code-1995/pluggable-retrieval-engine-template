---
name: retrieval-engineering
description: Change scoring, candidate selection, hybrid ranking, filtering or reranking behavior.
---

# Retrieval Engineering

Trace the [retrieval strategy](../../../src/retrieval_engine/strategies/retrieval/) through both index adapters. Check normalization before using dot products. Sparse keys represent token IDs. MaxSim takes one maximum per query vector, then sums. Keep candidate depth independent of final top K.

Propagate caller scope and filters to every branch before limiting candidates. Combine each signal once. Collapse duplicate contributions by namespaced key, reject inconsistent revisions and break ties deterministically. Keep reranked hits inside the original candidate set.

Write a small numerical counterexample, including ties or an empty branch. Compare memory and Qdrant scores with tolerance. Run `make theory-check`, fusion tests and the affected synthetic benchmark. Record changes to thresholds and the expected tradeoff.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Document scoring assumptions, candidate depth, tie handling and the relevant worked example. Keep query and result types aligned with the retrieval ports.
