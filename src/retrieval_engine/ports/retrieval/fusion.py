from typing import Protocol


class RankFusion(Protocol):
    def rank(
        self, rankings: list[list[str]], limit: int
    ) -> list[tuple[str, float]]: ...
