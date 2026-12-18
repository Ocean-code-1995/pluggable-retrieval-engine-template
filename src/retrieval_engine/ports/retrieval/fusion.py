"""Specify how ranking strategies combine keys from multiple signal lists."""

from typing import Protocol


class RankFusion(Protocol):
    """Combine ordered candidate keys without comparing raw scores."""

    def rank(self, rankings: list[list[str]], limit: int) -> list[tuple[str, float]]:
        """Return up to the requested number of keys with fused scores."""
        ...
