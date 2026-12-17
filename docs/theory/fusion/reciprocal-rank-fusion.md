# Reciprocal rank fusion

[Handbook](../README.md) · [Next, weighting](weighted-rrf.md)

RRF combines positions. A signal can change its score scale without changing the fused result if the candidate list and order stay fixed.

$$
\boxed{\mathrm{RRF}(d)=\sum_{i\in I(d)}\frac{1}{c+r_i(d)}}
$$

$I(d)$ contains the rankings that returned passage $d$. Ranks $r_i$ start at one. The constant $c$ is 60 by default, following [Cormack, Clarke and Buettcher](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). It controls the drop between adjacent ranks.

![The dense, sparse and token rankings converge into one ranked list](../assets/fusion/flow.svg)

## Add each passage's contributions

| Passage | Dense rank | Sparse rank | Token rank | Sum | Score |
|---|---:|---:|---:|---|---:|
| A | 1 | 1 | 2 | $1/61+1/61+1/62$ | 0.048916 |
| B | 2 | 3 | 1 | $1/62+1/63+1/61$ | 0.048395 |
| C | 3 | 2 | 3 | $1/63+1/62+1/63$ | 0.047875 |

```python
import numpy as np

ranks = np.array([[1, 1, 2], [2, 3, 1], [3, 2, 3]])
contributions = 1 / (60 + ranks)
scores = contributions.sum(axis=1)
```

A wins even though B leads the token ranking. The maximum possible score with three equal votes is $3/61$. A score near 0.049 indicates agreement near the top. It says nothing about whether any passage actually answers the question.

## Three different controls

![Rank contribution curves for constants 10, 30, 60 and 100](../assets/fusion/decay.svg)

- **Rank constant** sets the contribution curve. The ratio between ranks 1 and 20 is $(c+20)/(c+1)$. It falls from 2.73 at 10 to 1.19 at 100.
- **Candidate depth** controls who can vote. At depth one, A gets two votes, B one, and C disappears. Missing passages receive zero from that signal. A deeper pool can change even the first result.
- **Final K** truncates the merged order. The engine requests at least K per branch. The benchmark uses 20 candidates per signal and evaluates up to K=10.

The [policy](../../../src/retrieval_engine/strategies/fusion/reciprocal_rank.py) removes duplicates within a list before numbering positions and sorts ties by stable chunk key. With $P$ input positions and $U$ unique candidates it takes $O(P+U\log U)$ time and $O(U)$ additional space. The [fusion protocol](../../../src/retrieval_engine/ports/retrieval/fusion.py) separates ranking from orchestration. See the [tests](../../../tests/unit/test_fusion.py).
