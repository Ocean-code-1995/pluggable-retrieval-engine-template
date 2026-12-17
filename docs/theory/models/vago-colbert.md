# VAGO MoEdernColBERT

[Handbook](../README.md) · [Pinned profile](../../../configurations/vago.yaml) · [Model card](https://huggingface.co/VAGOsolutions/SauerkrautLM-MoEdernColBERT-115M)

The [adapter](../../../src/retrieval_engine/adapters/embeddings/embedded/sentence_transformers_multivector.py) calls separate query and document methods. It checks lengths including the corresponding `[Q]` or `[D]` prefix. The adapter limits queries to 32 tokens and documents to 512, subject to the configured maximum. Retained output rows depend on tokenization and masking.

A VAGO query with three retained vectors and a passage with five produce

$$
(3\times128)(128\times5)\longrightarrow(3\times5)
\longrightarrow(3\times1)\longrightarrow\text{one score}.
$$

Zero-padding the four-dimensional [MaxSim example](../retrieval/multivector.md) to 128 dimensions leaves every dot product unchanged. Here is a smaller check on that property.

```python
import numpy as np

Q = np.eye(3)
D = np.vstack((Q, Q[:2]))
pad = lambda x: np.pad(x, ((0, 0), (0, 125)))
matrix = pad(Q) @ pad(D).T
assert matrix.shape == (3, 5) and matrix.max(axis=1).sum() == 3
```

Padding illustrates shape arithmetic. It cannot convert between separately trained embedding spaces. The [mixed encoder](../../../src/retrieval_engine/bootstrap/composite.py) keeps VAGO and BGE in separate interpreters and combines their outputs by name. Each query vector is scored against its own model's passage vectors. [Fusion](../retrieval/hybrid.md) then uses their ranks.

Each token row takes 512 raw float32 bytes. MaxSim work grows with the product of the retained lengths. The model supplies multivectors in this template. Review the pinned custom code before enabling it. For the late-interaction design see [ColBERT](https://arxiv.org/abs/2004.12832).
