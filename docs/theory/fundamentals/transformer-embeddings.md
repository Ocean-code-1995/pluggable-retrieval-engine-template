# From text to hidden states

[Handbook](../README.md) · [Next, dense retrieval](../retrieval/dense.md)

Tokenization maps text to IDs. A transformer contextualizes each position using its neighbors. The same token can receive different hidden states in a warranty clause and a battery specification.

```mermaid
flowchart TD
    T["Text and special tokens"] --> I["Token IDs and attention mask"]
    I --> E["Embedding lookup and position information"]
    E --> H["Transformer blocks → hidden states H"]
    H --> C["CLS row → normalize → dense"]
    H --> S["Scalar projection → ReLU → group by token ID"]
    H --> M["Token projection → mask → normalize rows"]
```

This diagram shows the three BGE-M3 outputs. A single attention head inside a block uses projected queries, keys and values from the same sequence. In the unmasked case,

$$
\operatorname{Attention}(Q,K,V)=\operatorname{softmax}_{row}
\left(\frac{QK^\top}{\sqrt{d_k}}\right)V .
$$

For two positions, use identity projections and identity input. The first logit row is $(1/\sqrt 2,0)$. After softmax the first output row is approximately $(0.670,0.330)$.

```python
import numpy as np

Q = K = V = np.eye(2)
logits = Q @ K.T / np.sqrt(2)
e = np.exp(logits - logits.max(axis=1, keepdims=True))
output = (e / e.sum(axis=1, keepdims=True)) @ V
```

Real blocks include multiple heads, masks, residual paths and feed-forward layers. Dense attention over $L$ positions forms $L^2$ pairwise logits per head, with $O(L^2 d_k)$ work for the query-key product. A retrieval engine can precompute document representations because query and passage are encoded separately. [MaxSim](../retrieval/multivector.md) compares them later, without this softmax.

See [Attention Is All You Need](https://arxiv.org/abs/1706.03762) and the [BGE adapter](../../../src/retrieval_engine/adapters/embeddings/embedded/flag_embedding.py).
