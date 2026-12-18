"""Decouple the retrieval application service from concrete ranking algorithms."""

from typing import Protocol

from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import RetrievalResult


class Retriever(Protocol):
    """Let application services execute interchangeable retrieval strategies.

    A strategy can search one vector space, fuse independent rankings or
    rerank an existing candidate set. Each implementation must preserve
    the caller's source scope and filters through every retrieval step.
    """

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Return ranked evidence for the scoped query, possibly with no hits.

        Args:
            query: Search text, permitted sources, filters and final result limit.

        Returns:
            At most the requested number of hits in relevance order. An empty
            tuple means the search completed without matching evidence.
        """
        ...
