# Dense retrieval

[Handbook](../README.md) · [Next, sparse retrieval](sparse.md)

One vector summarizes the question and one summarizes each passage. This is useful for paraphrases such as “run unplugged” and “battery endurance”. Nearby product versions can also look deceptively similar.

## Multiply once for all passages

For normalized rows the score is $s_i=\hat d_i\hat q^\top$. Each product uses coordinates from the same model. In three illustrative dimensions,

$$
Dq^\top=
\begin{bmatrix}
0.8&0.6&0\\
0.6&0.8&0\\
0&0&1
\end{bmatrix}
\begin{bmatrix}0.8\\0.6\\0\end{bmatrix}
=\begin{bmatrix}1.00\\0.96\\0.00\end{bmatrix}.
$$

![Row times column with the three partial products for passage B](../assets/dense/product.svg)

A matches perfectly. B scores $0.6(0.8)+0.8(0.6)=0.96$ despite referring to V1. C points along a different axis.

```python
import numpy as np

q = np.array([0.8, 0.6, 0])
D = np.array([[0.8, 0.6, 0], [0.6, 0.8, 0], [0, 0, 1]])
scores = D @ q
order = np.argsort(-scores)
```

An exhaustive scan costs $O(Nd)$ time and $O(Nd)$ storage. Approximate indexes can trade some recall for speed. If a revision is a hard constraint, expose it as a filterable metadata field and apply the filter before ranking.

The [dense retriever](../../../src/retrieval_engine/strategies/retrieval/vector.py) asks the encoder for one query vector. The [Qdrant schema](../../../src/retrieval_engine/adapters/indexes/qdrant/schema.py) uses cosine. See [BGE-M3](../models/bge-m3.md) for pooling and [the BGE paper](https://arxiv.org/html/2402.03216v1) for training.
