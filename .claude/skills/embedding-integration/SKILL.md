---
name: embedding-integration
description: Integrate or change an encoder, model revision, embedding runtime or vector schema.
---

# Embedding Integration

Read [embedding profiles](../../../docs/operations.md#embeddings). Record the model and revision, query and document prefixes, dimensions, representations, tokenizer, special tokens, input limits and normalization. Test both sides of the limit. Reject silent truncation, nonfinite output, missing modes and incorrect batch order.

Expose capabilities through the encoder port. Keep optional dependencies isolated and validate the profile before loading weights. Require review of custom model code. Use separate processes for incompatible dependencies. Do not compare vectors from different spaces.

Check the schema fingerprint and decide whether a fresh collection and reindex are needed. Exercise fixtures with fakes before opt-in model checks. Compare scores using `make check-model PROFILE=configurations/bge.yaml` for the BGE example. Document compute, network access and deployment constraints.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Use the domain vector aliases and document dimensions, normalization, batch order and failures. Keep provider settings imports type-only inside adapters.
