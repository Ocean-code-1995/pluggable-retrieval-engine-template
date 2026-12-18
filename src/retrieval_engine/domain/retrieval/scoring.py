"""Compute exact similarity scores and visibility for in-memory retrieval."""

from collections.abc import Collection, Mapping, Sequence
from typing import cast

from ..documents.chunk import Chunk
from ..embeddings.specification import (
    DenseVector,
    MultiVector,
    SparseVector,
    Vector,
)


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    """Sum corresponding products, rejecting vectors of unequal length."""
    return sum(x * y for x, y in zip(a, b, strict=True))


def similarity(mode: str, q: Vector, d: Vector) -> float:
    """Score compatible vectors in the selected representation.

    Dense inputs use a dot product on unit vectors. Sparse inputs contribute
    only overlapping token weights. MaxSim sums the best document-token
    match for each query token. See docs/theory for numerical examples.

    Args:
        mode: Dense, sparse or multivector scoring rule.
        q: Encoded query in the same vector space as the document.
        d: Passage representation with the corresponding shape.

    Returns:
        A higher-is-better similarity. Scores from different modes need
        not be numerically comparable.
    """
    if mode == "sparse":
        weights = cast(SparseVector, d)
        return sum(v * weights.get(k, 0) for k, v in cast(SparseVector, q).items())
    if mode == "multivector":
        tokens = cast(MultiVector, d)
        return sum(max(dot(x, y) for y in tokens) for x in cast(MultiVector, q))
    return dot(cast(DenseVector, q), cast(DenseVector, d))


metrics = {"dense": "cosine", "sparse": "dot", "multivector": "max_sim"}


def matches(
    chunk: Chunk, sources: Collection[str], filters: Mapping[str, object]
) -> bool:
    """Require source access and exact type and value matches for every filter."""
    return ("*" in sources or chunk.namespace in sources) and all(
        type(chunk.metadata.get(k)) is type(v) and chunk.metadata.get(k) == v
        for k, v in filters.items()
    )
