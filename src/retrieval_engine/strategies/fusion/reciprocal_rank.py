"""Merge independent rankings using reciprocal rank fusion."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ReciprocalRank:
    """Combine ordered lists using positive weights and a shared rank constant.

    Each distinct key contributes weight / (constant + rank) per list,
    with ranks starting at one. Missing keys contribute zero.
    See docs/theory/fusion/reciprocal-rank-fusion.md for worked examples.
    """

    weights: tuple[float, ...] = ()
    constant: int = 60

    def rank(self, rankings: list[list[str]], limit: int) -> list[tuple[str, float]]:
        """Deduplicate each ranking, sum contributions and break ties by key.

        Args:
            rankings: Storage keys in descending relevance order per signal.
            limit: Number of entries retained after fusion.

        Returns:
            Key and score pairs ordered by descending fused score.

        Raises:
            ValueError: If weights are invalid, their count differs from
                the number of rankings or the constant is below one.
        """
        if self.constant < 1 or any(
            not math.isfinite(w) or w <= 0 for w in self.weights
        ):
            raise ValueError("invalid_fusion_parameters")
        scores: dict[str, float] = {}
        weights = self.weights or (1.0,) * len(rankings)
        for ranking, weight in zip(rankings, weights, strict=True):
            for rank, key in enumerate(dict.fromkeys(ranking), 1):
                scores[key] = scores.get(key, 0.0) + weight / (self.constant + rank)
        return sorted(scores.items(), key=lambda item: (-item[1], item[0]))[:limit]
