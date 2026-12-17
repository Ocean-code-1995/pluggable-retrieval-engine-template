# Direction, length and similarity

[Handbook](../README.md) · [Next, transformer embeddings](transformer-embeddings.md)

![A unit query and two candidate vectors plotted on the unit circle](../assets/dense/geometry.svg)

The dot product grows with both alignment and length. Cosine measures the angle. For nonzero rows $x,y$,

$$
\|x\|_2=\sqrt{\sum_j x_j^2},\qquad
\hat x=\frac{x}{\|x\|_2},\qquad
\cos(x,y)=\frac{xy^\top}{\|x\|_2\|y\|_2}=\hat x\hat y^\top .
$$

Take $x=(4,3)$ and $y=(3,4)$. Each length is 5. Their dot product is 24 and their cosine is $24/25=0.96$. Doubling $x$ doubles the dot product while preserving the angle. On the unit sphere, squared Euclidean distance is $2-2\cos(x,y)=0.08$.

```python
import numpy as np

x, y = np.array([4.0, 3.0]), np.array([3.0, 4.0])
u, v = x / np.linalg.norm(x), y / np.linalg.norm(y)
cosine = u @ v
distance_squared = np.sum((u - v) ** 2)
```

Each operation costs $O(d)$. Normalization loses information in length. Keep learned sparse weights at their original scale. The [encoder boundary](../../../src/retrieval_engine/bootstrap/embeddings.py) rejects zero or nonfinite dense and token vectors. The [memory scorer](../../../src/retrieval_engine/domain/retrieval/scoring.py) then uses their dot products.

Further reading in [Stanford's treatment of dot products and cosine](https://nlp.stanford.edu/IR-book/html/htmledition/dot-products-1.html).
