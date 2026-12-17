# Learned sparse retrieval

[Handbook](../README.md) · [Next, token interactions](multivector.md)

Here the axes identify vocabulary entries. A high weight on the revision can distinguish B from A even when their dense directions nearly coincide.

## From hidden state to weight

For hidden states $H\in\mathbb R^{L\times d}$, a learned column $w$ and scalar bias $b$, compute $a=\max(0,Hw+b\mathbf 1)$ elementwise. With zero bias,

$$
\begin{bmatrix}.2&.4&.8\\.1&.3&.2\\.9&.1&.4\end{bmatrix}
\begin{bmatrix}.5\\.3\\.8\end{bmatrix}
=\begin{bmatrix}.86\\.30\\.80\end{bmatrix}.
$$

The first position contributes $.10+.12+.64=.86$. For a retained token ID $t$, BGE-M3 uses the largest positive value among its occurrences. Thus positions with IDs $(7,9,7)$ yield weights $\{7:0.86,9:0.30\}$. Zero coordinates are implicit.

![Three positions project to weights and repeated ID 7 retains its maximum](../assets/sparse/weights.svg)

## Score the overlapping IDs

For a separate five-coordinate example, use the vocabulary **NX-100, V2, V1, battery, warranty**. Actual tokenizers may split these labels. With $q=(.2,1,0,.9,0)$,

$$
s(q,d)=\sum_{t\in\mathrm{supp}(q)\cap\mathrm{supp}(d)}q_t d_t .
$$

![Vocabulary matrix with zero entries muted and row scores on the right](../assets/sparse/vocabulary.svg)

A scores $.04+1+.81=1.85$. B receives $.04+.81=.85$. C receives $.04+1=1.04$. The order **A, C, B** shows the effect of weighting V2 above battery.

```python
import numpy as np

H = np.array([[0.2, 0.4, 0.8], [0.1, 0.3, 0.2], [0.9, 0.1, 0.4]])
a = np.maximum(0, H @ [0.5, 0.3, 0.8])
pooled = np.zeros(10)
np.maximum.at(pooled, [7, 9, 7], a)
q = np.array([0.2, 1, 0, 0.9, 0])
D = np.array([[0.2, 1, 0, 0.9, 0], [0.2, 0, 1, 0.9, 0], [0.2, 1, 0, 0, 0.8]])
scores = D @ q
```

The dense display is for arithmetic. The [in-memory scorer](../../../src/retrieval_engine/domain/retrieval/scoring.py) probes a dictionary once per nonzero query weight per passage. An inverted index can instead visit posting lists for the query IDs. Storage grows with the number of retained pairs. Without overlapping IDs, this scorer returns zero even for a paraphrase.

See the [BGE-M3 paper](https://arxiv.org/html/2402.03216v1) and the [adapter's lexical weights](../../../src/retrieval_engine/adapters/embeddings/embedded/flag_embedding.py).
