# BGE-M3

[Handbook](../README.md) · [BGE triple profile](../../../configurations/bge_triple.yaml)

One encoder can express three views of a passage. The [paper](https://arxiv.org/html/2402.03216v1) describes the shared backbone and the three training objectives. The [adapter](../../../src/retrieval_engine/adapters/embeddings/embedded/flag_embedding.py) requests only the configured outputs in a single call per batch.

| Output | Operation on the final hidden states | Score |
|---|---|---|
| Dense | Normalize the CLS row, width 1,024 | [Cosine](../retrieval/dense.md) |
| Sparse | Project each position to a scalar, apply ReLU and group by eligible token ID | [Sparse dot](../retrieval/sparse.md) |
| Multivector | Project token rows, remove padding and omit CLS, normalize each retained row | [MaxSim](../retrieval/multivector.md) |

## What changes with pooling?

Suppose the first row is CLS and the next two rows describe the product and revision. With $\hat x=x/\|x\|_2$, the dense vector is $\widehat{H_0}=(.8,.6)$. Averaging these rows would give a direction proportional to $(4,5)$ instead.

```python
import numpy as np

H = np.array([[4.0, 3.0], [0.0, 1.0], [0.0, 1.0]])
dense = H[0] / np.linalg.norm(H[0])
mean = H.mean(axis=0)
assert not np.allclose(dense, mean / np.linalg.norm(mean))
```

The installed FlagEmbedding encoder defaults to CLS. Its lexical output excludes designated special tokens and keeps the maximum positive weight per token ID. Candidate depth applies to ranked passages. It does not prune the model's vocabulary weights to a fixed count.

For 20 retained rows the raw float32 token matrix costs $20\cdot1024\cdot4=81{,}920$ bytes, versus 4,096 for one dense vector. Shared inference saves repeated encoding, while storing all signals still incurs their combined storage cost. See [transformer flow](../fundamentals/transformer-embeddings.md) and [model setup](../../operations.md#embeddings).
