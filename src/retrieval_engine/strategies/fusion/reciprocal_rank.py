import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ReciprocalRank:
    weights: tuple[float, ...] = ()
    constant: int = 60

    def rank(self, rankings: list[list[str]], limit: int) -> list[tuple[str, float]]:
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
