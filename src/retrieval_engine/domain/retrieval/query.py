"""Represent retrieval constraints independently of API request formats."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class RetrievalQuery:
    """Define a search over text, metadata and authorized source namespaces.

    Attributes:
        text: Nonblank text to encode in query mode.
        top_k: Maximum number of results after ranking.
        filters: Metadata equalities that must all hold.
        sources: Allowed connectors. A wildcard permits every source and
            an empty tuple permits none.
    """

    text: str
    top_k: int = 5
    filters: dict[str, str | int | bool] = field(default_factory=dict)
    sources: tuple[str, ...] = ("*",)

    def __post_init__(self) -> None:
        """Reject empty query text and nonpositive result limits."""
        if not self.text.strip() or self.top_k < 1:
            raise ValueError("invalid_query")
