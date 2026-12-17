# Multivector retrieval and MaxSim

[Handbook](../README.md) · [Next, BM25](bm25.md)

Late interaction preserves several vectors per passage. Each query vector selects its best passage partner independently. A passage token can win more than once.

$$
Q\in\mathbb R^{m\times d},\quad D\in\mathbb R^{n\times d},\quad
S=QD^\top,\qquad
\operatorname{MaxSim}(Q,D)=\sum_{i=1}^{m}\max_{1\le j\le n} S_{ij}.
$$

## Read across each query row

Use the first three unit axes of four-dimensional space as query rows. Construct unit passage rows by adding a fourth coordinate. Multiplying by the query selects the first three coordinates of each passage row.

![Token similarities for passage A with a maximum per query row](../assets/multivector/maxsim.svg)

For A the best matches sum to $.95+.80+.90=2.65$. In B the V1 token still partly matches V2. Stronger product and topic matches push B to $1+.70+1=2.70$. C scores $.96+.90+.10=1.96$. This **B, A, C** ranking illustrates a revision error. Real values depend on the trained encoder.

```python
import numpy as np

Q = np.eye(4)[:3]


def passage(rows):
    x = np.array(rows)
    return np.column_stack((x, np.sqrt(1 - (x * x).sum(axis=1))))


A = passage(
    [[0.95, 0.1, 0.1], [0.1, 0.8, 0.2], [0.1, 0.1, 0.9], [0, 0.2, 0.4], [0, 0.1, 0.3]]
)
B = passage([[1, 0, 0], [0, 0.7, 0], [0, 0, 1]])
C = passage([[0.96, 0, 0], [0, 0.9, 0], [0, 0, 0.1]])
matrices = [Q @ doc.T for doc in (A, B, C)]
scores = [s.max(axis=1).sum() for s in matrices]
```

The sum depends on query length. Swapping query and passage changes the reduction. Taking one maximum over the entire matrix would discard all but one query token.

| Exact scoring | Dense | MaxSim |
|---|---|---|
| Work per passage | $O(d)$ | $O(mnd)$ |
| Passage storage | $O(d)$ | $O(nd)$ |
| Intermediate similarities | One | $mn$ if materialized |

A streaming implementation can retain just the running maxima. The [reference scorer](../../../src/retrieval_engine/domain/retrieval/scoring.py) uses nested reductions. The [benchmark](../../../evaluation/experiments/exact.py) packs variable-length passages and reduces at their offsets. The [Qdrant schema](../../../src/retrieval_engine/adapters/indexes/qdrant/schema.py) selects MAX_SIM. See [ColBERT](https://arxiv.org/abs/2004.12832) and [VAGO](../models/vago-colbert.md).
