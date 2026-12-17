# Vector spaces and shapes

[Handbook](../README.md) · [Next, similarity](similarity-metrics.md)

A representation assigns coordinates to an input. Dense coordinates come from the encoder. Sparse coordinates identify vocabulary entries. Token matrices keep a row for each retained token.

| Object | Shape | What one row means |
|---|---|---|
| Dense corpus $D$ | $N \times d$ | One passage |
| Sparse corpus $X$ | $N \times \lvert V\rvert$ | One passage, usually stored as pairs |
| Token matrix $D_A$ | $n \times d$ | One token of A |
| Query matrix $Q$ | $m \times d$ | One query token |

For example, stack A, B and C as rows. Multiplying by the query column removes the coordinate axis and leaves one number per passage.

$$
\underbrace{D}_{3\times3}\underbrace{q^\top}_{3\times1}
=\underbrace{s}_{3\times1}
$$

```python
import numpy as np

D = np.array([[0.8, 0.6, 0], [0.6, 0.8, 0], [0, 0, 1]])
q = np.array([[0.8, 0.6, 0]])
scores = D @ q.T
assert scores.shape == (3, 1)
```

Shape agreement is necessary but insufficient. Two encoders can have the same width and assign different meanings to each axis. Encode both sides with compatible model revisions and preprocessing. Fuse rankings when spaces differ.

A float32 matrix costs $4Nd$ bytes before metadata. A thousand 1,024-wide rows occupy 4,096,000 bytes. Storing 20 such rows per passage multiplies that cost by 20. See the [schema fingerprint](../../../src/retrieval_engine/adapters/indexes/qdrant/schema.py) and [vector space model](https://nlp.stanford.edu/IR-book/html/htmledition/the-vector-space-model-for-scoring-1.html).
