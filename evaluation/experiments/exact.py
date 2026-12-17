"""Exhaustive CPU scoring over packed document vectors."""

import numpy as np

from retrieval_engine.domain.retrieval.scoring import matches, similarity


class Exact:
    def __init__(self, chunks, rows, mode):
        self.chunks = chunks
        self.mode = mode
        values = [row[mode] for row in rows]
        if mode == "sparse":
            self.values = values
            self.size = sum(map(len, values)) * 8
        else:
            if mode == "multivector":
                self.starts = np.cumsum([0] + list(map(len, values[:-1])))
                self.values = np.concatenate(values)
            else:
                self.values = np.stack(values)
            self.size = self.values.nbytes

    def rank(self, vector, filters, depth):
        if self.mode == "sparse":
            scores = [similarity("sparse", vector, row) for row in self.values]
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
