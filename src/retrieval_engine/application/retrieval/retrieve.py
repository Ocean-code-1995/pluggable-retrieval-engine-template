"""Apply application search policy around the configured retrieval strategy."""

from collections.abc import Collection, Mapping

from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import RetrievalResult
from ...ports.retrieval.retriever import Retriever


class Retrieve:
    """Enforce query limits before ranking and a score floor after retrieval."""

    def __init__(
        self,
        strategy: Retriever,
        limit: int,
        fields: Collection[str],
        minimum: float | None,
    ) -> None:
        """Bind a retriever to the result limit, filter allowlist and score floor."""
        self.strategy = strategy
        self.limit = limit
        self.fields = fields
        self.minimum = minimum

    def validate(self, filters: Mapping[str, object]) -> None:
        """Reject metadata keys outside the configured filter allowlist."""
        if set(filters) - set(self.fields):
            raise ValueError("unsupported_filter")

    async def execute(self, q: RetrievalQuery) -> RetrievalResult:
        """Run a scoped query and retain hits meeting the configured score floor.

        A minimum requires a numeric score. Without a floor, unscored hits
        retain their original positions in the ranking.

        Raises:
            ValueError: If filters or result count exceed the configured permissions.
        """
        self.validate(q.filters)
        if q.top_k > self.limit:
            raise ValueError("top_k_limit")
        result = await self.strategy.retrieve(q)
        return RetrievalResult(
            tuple(
                h
                for h in result.hits
                if self.minimum is None
                or (h.score is not None and h.score >= self.minimum)
            )
        )
