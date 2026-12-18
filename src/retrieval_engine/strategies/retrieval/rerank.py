"""Compose a second ranking pass while preserving the original evidence scope."""

from dataclasses import dataclass, replace
from typing import Protocol

from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import Hit, RetrievalResult
from ...ports.retrieval.retriever import Retriever


class Reranker(Protocol):
    """Reorder an existing candidate set using the original query text."""

    async def rerank(self, query: str, hits: tuple[Hit, ...]) -> list[Hit]:
        """Return rescored candidates in descending relevance order."""
        ...


@dataclass
class RerankingRetriever:
    """Decorate retrieval with a second ranking pass over a wider candidate set."""

    retriever: Retriever
    reranker: Reranker
    candidates: int = 50

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Keep only reranked hits whose citations appeared in the candidate set."""
        result = await self.retriever.retrieve(
            replace(query, top_k=max(self.candidates, query.top_k))
        )
        ranked = await self.reranker.rerank(query.text, result.hits)
        valid = {h.chunk.citation for h in result.hits}
        return RetrievalResult(
            tuple(h for h in ranked if h.chunk.citation in valid)[: query.top_k]
        )
