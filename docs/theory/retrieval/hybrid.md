# Hybrid retrieval

[Handbook](../README.md) · [Next, RRF](../fusion/reciprocal-rank-fusion.md)

The dense and token rankings favor the battery topic. Sparse retrieval gives extra weight to the revision. How should the engine resolve a disagreement?

| Signal | A | B | C | Order |
|---|---:|---:|---:|---|
| Dense cosine | 1.00 | 0.96 | 0.00 | A B C |
| Sparse dot | 1.85 | 0.85 | 1.04 | A C B |
| Token MaxSim | 2.65 | 2.70 | 1.96 | B A C |

```mermaid
flowchart LR
    Q[Scoped query] --> B[BGE-M3]
    Q --> V[VAGO]
    B --> D[Dense ranking]
    B --> S[Sparse ranking]
    V --> M[Token ranking]
    D --> R[One RRF pass]
    S --> R
    M --> R
    R --> K[Top K evidence]
```

For the [mixed profile](../../../configurations/mixed.yaml), BGE shares one forward pass across dense and sparse. VAGO independently supplies the token ranking. [BGE triple](../../../configurations/bge_triple.yaml) obtains all three from one model. Both plans send independent rankings to the same fusion policy.

A raw sum would let the relative units decide the influence of each signal. Multiplying the third row by 100 leaves its ordering unchanged but changes the raw-sum winner from A to B.

```python
import numpy as np

signals = np.array([[1, 0.96, 0], [1.85, 0.85, 1.04], [2.65, 2.7, 1.96]])
orders = np.argsort(-signals, axis=1)
assert signals.sum(axis=0).argmax() == 0
assert (np.array([1, 1, 100]) @ signals).argmax() == 1
```

The [hybrid strategy](../../../src/retrieval_engine/strategies/retrieval/hybrid.py) propagates scope and filters into every search, expands candidate depth to at least the requested limit and checks matching chunk keys for conflicting payloads. Flat fusion preserves each signal's vote. Fusing dense and sparse first would throw away their individual ranks.

Work includes each search plus merging the candidate union. The slowest parallel branch limits latency, and separate indexes add consistency checks. See [storage options](../../benchmarks.md) and [the original RRF study](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf).
