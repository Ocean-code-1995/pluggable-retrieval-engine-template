# Weighted reciprocal rank fusion

[Handbook](../README.md) · [Next, evaluation](../evaluation/ranking-metrics.md)

Give each ranking a finite positive weight. A weight scales every contribution from that ranking.

$$
\boxed{\mathrm{WRRF}(d)=\sum_{i\in I(d)}\frac{w_i}{c+r_i(d)}}
$$

## When does the winner change?

Keep dense and sparse at 1 and raise the token weight to 4. For A the sum becomes $2/61+4/62$. For B it becomes $1/62+1/63+4/61$.

![Each segment shows a weighted rank contribution](../assets/fusion/weighted.svg)

| Passage | Equal weights | Weights 1, 1, 4 |
|---|---:|---:|
| A | 0.048916 | 0.097303 |
| B | 0.048395 | 0.097576 |
| C | 0.047875 | 0.095494 |

The wrong revision wins. The exact crossover follows by equating A and B. For token weight $w$,

$$
w^*=\frac{2/61-1/62-1/63}{1/61-1/62}
=1+\frac{124}{63}\approx2.9683 .
$$

```python
import numpy as np

ranks = np.array([[1, 1, 2], [2, 3, 1], [3, 2, 3]])
contributions = np.array([1.0, 1.0, 4.0]) / (60 + ranks)
scores = contributions.sum(axis=1)
```

Use these illustrative settings with the [mixed profile](../../../configurations/mixed.yaml).

```yaml
search:
  strategy: hybrid
  fusion: weighted_reciprocal_rank
  weights: {dense: 1.0, sparse: 1.0, multivector: 4.0}
  candidate_depth: 20
  rank_constant: 60
```

The [builder](../../../src/retrieval_engine/bootstrap/retrieval.py) maps names to the encoder's representation order. The [experiment suite](../../../evaluation/suites/embedding_comparison.yaml) uses positional weights in source order. The [measured comparison](../../benchmarks.md) used equal weights.

Cost matches [ordinary RRF](reciprocal-rank-fusion.md). Scaling every weight equally preserves the order but changes absolute thresholds. Tune on a development split, freeze the settings and evaluate on unseen product families. Keep the same depth and measure unsupported questions separately. This is a linear weighting extension of [RRF](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf).
