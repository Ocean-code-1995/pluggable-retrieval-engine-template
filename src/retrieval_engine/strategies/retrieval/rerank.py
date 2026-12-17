from dataclasses import dataclass, replace
from typing import Protocol

from ...domain.retrieval.result import Hit, RetrievalResult
from ...ports.retrieval.retriever import Retriever


class Reranker(Protocol):
    async def rerank(self, query: str, hits: tuple[Hit, ...]) -> list[Hit]: ...


@dataclass
class RerankingRetriever:
    retriever: Retriever
    reranker: Reranker
    candidates: int = 50

    async def retrieve(self, query) -> RetrievalResult:
        result = await self.retriever.retrieve(
            replace(query, top_k=max(self.candidates, query.top_k))
        )
        ranked = await self.reranker.rerank(query.text, result.hits)
        valid = {h.chunk.citation for h in result.hits}
        return RetrievalResult(
            tuple(h for h in ranked if h.chunk.citation in valid)[: query.top_k]
        )
