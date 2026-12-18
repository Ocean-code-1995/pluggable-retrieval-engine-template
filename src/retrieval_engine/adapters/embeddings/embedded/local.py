"""Enable reproducible offline retrieval without downloading neural weights."""

from __future__ import annotations

import re
from hashlib import blake2b
from typing import TYPE_CHECKING

from ....domain.embeddings.specification import Vector

if TYPE_CHECKING:
    from retrieval_engine.config.embeddings.embedded import Embedded


class Local:
    """Provide deterministic token hashing for offline retrieval examples."""

    def __init__(self, s: Embedded) -> None:
        """Retain the hash dimension and word limit for offline batches."""
        self.s = s

    def run(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Count case-folded words in fixed hash buckets for each input."""
        rows: list[dict[str, Vector]] = []
        for t in texts:
            words = re.findall(r"\w+", t.casefold())
            if not words or len(words) > self.s.max_tokens:
                raise ValueError("invalid_token_count")
            v = [0.0] * self.s.dimension
            for word in words:
                v[
                    int.from_bytes(blake2b(word.encode(), digest_size=8).digest())
                    % len(v)
                ] += 1
            rows.append({"dense": v})
        return rows
