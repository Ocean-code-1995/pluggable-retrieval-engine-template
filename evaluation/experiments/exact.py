"""Exhaustive CPU scoring over packed document vectors."""

from collections.abc import Mapping, Sequence
from typing import cast

import numpy as np
from numpy.typing import NDArray

from retrieval_engine.domain.documents.chunk import Chunk
from retrieval_engine.domain.embeddings.specification import Vector
from retrieval_engine.domain.retrieval.scoring import matches, similarity

type Packed = Vector | NDArray[np.float32]


class Exact:
    """Pack document vectors for exhaustive CPU comparisons without ANN effects."""

    def __init__(
        self, chunks: list[Chunk], rows: Sequence[Mapping[str, Packed]], mode: str
    ) -> None:
        """Pack one representation and record the storage cost of its values."""
        self.chunks = chunks
        self.mode = mode
        values = [row[mode] for row in rows]
        if mode == "sparse":
            self.sparse = cast(list[dict[int, float]], values)
            self.size = sum(map(len, values)) * 8
        else:
            arrays = cast(list[NDArray[np.float32]], values)
            if mode == "multivector":
                self.starts = np.cumsum([0] + list(map(len, values[:-1])))
                self.values = np.concatenate(arrays)
            else:
                self.values = np.stack(arrays)
            self.size = self.values.nbytes

    def rank(
        self, vector: Vector, filters: Mapping[str, object], depth: int
    ) -> list[str]:
        """Score visible passages and return ordered storage keys up to depth."""
        if self.mode == "sparse":
            scores: list[float] | NDArray[np.float32] = [
                similarity("sparse", vector, row) for row in self.sparse
            ]
        else:
            scores = np.asarray(vector, dtype=np.float32) @ self.values.T
            if self.mode == "multivector":
                scores = np.maximum.reduceat(scores, self.starts, axis=1).sum(axis=0)
        pairs = [
            (-float(score), chunk.key)
            for chunk, score in zip(self.chunks, scores, strict=True)
            if (self.mode != "sparse" or score > 0) and matches(chunk, ("*",), filters)
        ]
        return [key for _, key in sorted(pairs)[:depth]]
