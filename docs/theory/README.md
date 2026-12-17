# Retrieval theory and mathematics

**How long does the NX-100 V2 battery last?** A search for this question can find the right product and still return the wrong revision. Follow the three passages below from embeddings to an agent's evidence.

| Key | Chunk ID | Passage from [Northstar Advanced](../../examples/datasets/northstar_advanced/generate.py) |
|---|---|---|
| A | NX-100-2-0 | NX-100 V2 — Battery endurance is 12 hours between charges. |
| B | NX-100-1-0 | NX-100 V1 — Battery endurance is 11 hours between charges. |
| C | NX-100-2-1 | NX-100 V2 — Warranty coverage lasts 15 months. |

Only **A** answers this question. B has the wrong version. C has the right version and the wrong subject. The passages come from the generator. The question, small vectors and token boundaries are teaching examples. The [measured comparison](evaluation/retrieval-diagnostics.md) uses real encoders.

![Three rankings feeding one fusion step](assets/fusion/flow.svg)

## Reading guide

| Question | Chapters |
|---|---|
| What do the rows and columns mean? | [Vector spaces](fundamentals/vector-spaces.md) · [Similarity metrics](fundamentals/similarity-metrics.md) · [Transformer embeddings](fundamentals/transformer-embeddings.md) |
| How does a query become a ranking? | [Dense](retrieval/dense.md) · [Learned sparse](retrieval/sparse.md) · [Multivector](retrieval/multivector.md) · [BM25](retrieval/bm25.md) |
| How can several retrievers agree or disagree? | [Hybrid retrieval](retrieval/hybrid.md) · [Reciprocal rank fusion](fusion/reciprocal-rank-fusion.md) · [Weighted RRF](fusion/weighted-rrf.md) |
| Which outputs can the models supply? | [BGE-M3](models/bge-m3.md) · [VAGO ColBERT](models/vago-colbert.md) |
| How do we know whether the ranking helps? | [Ranking metrics](evaluation/ranking-metrics.md) · [Retrieval diagnostics](evaluation/retrieval-diagnostics.md) |

Use the [Word ingestion tutorial](../tutorials/from-word-to-retrieval.md) for the upstream boundary and the [agent guide](../agents.md) for the downstream boundary. An agent should cite A and preserve its revision. An RRF score alone cannot establish the answer.

## Reproduce the examples

Run `make setup` once. Each Python block is self-contained. Run `make theory-check` to execute the examples, compare them with the engine and check the SVGs. Run `make theory-figures` to regenerate the diagrams from the [figure sources](../../scripts/theory/). No neural model download is needed. The [benchmark guide](../benchmarks.md) covers inference.

Throughout, vectors are rows unless transposed. $N$ counts passages, $d$ counts coordinates, $m$ and $n$ count query and passage vectors, and $K$ limits returned results. Costs describe exact scoring before indexing optimizations.
