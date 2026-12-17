# How to measure a ranking

[Handbook](../README.md) · [Next, diagnostics](retrieval-diagnostics.md)

Change the task slightly. **How did battery life change between V1 and V2?** Now both A and B matter. Suppose the engine returns C, A, B. Binary relevance at each rank is $g=(0,1,1)$, with relevant set $R=\{A,B\}$.

![At rank two one relevant item is inside the cutoff and one is missed](../assets/evaluation/cutoff.svg)

$$
P@K=\frac{\sum_{i=1}^{K}g_i}{K},\qquad
R@K=\frac{\sum_{i=1}^{K}g_i}{|R|}.
$$

At two results, precision and recall both equal $1/2$. At three, precision falls to $2/3$ and recall rises to 1. An agent needs both passages to support the increase from 11 to 12 hours.

Reciprocal rank is $1/r$ for the first relevant position within K, or zero when none appears. MRR is its mean across answerable queries. Here RR@3 is $1/2$. It cannot tell whether the second passage was found.

$$
\mathrm{DCG}@K=\sum_{i=1}^K\frac{g_i}{\log_2(i+1)},\qquad
\mathrm{nDCG}@K=\frac{\mathrm{DCG}@K}{\mathrm{IDCG}@K}.
$$

The ideal order puts both hits first. At three, the numerator is $1/\log_2 3+1/2$ and the denominator is $1+1/\log_2 3$. The result is approximately 0.6934.

```python
import numpy as np

g = np.array([0, 1, 1])
discount = 1 / np.log2(np.arange(2, 5))
ndcg = (g @ discount) / (np.array([1, 1, 0]) @ discount)
precision = g.sum() / 3
recall = g.sum() / 2
rr = 1 / (np.flatnonzero(g)[0] + 1)
```

Use distinct passage IDs. Unfilled positions count as misses. The [metric implementation](../../../evaluation/metrics.py) computes gains for the first K results and [comparison code](../../../evaluation/experiments/comparison.py) averages per question. With set membership this requires $O(K)$ scoring work per question. Unsupported questions have no ideal gain and are evaluated separately.

See [Stanford's evaluation of ranked retrieval](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html).
