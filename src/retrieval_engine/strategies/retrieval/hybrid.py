import asyncio
from dataclasses import dataclass, replace

from ...domain.retrieval.result import Hit, RetrievalResult
from ...ports.embeddings.combined import Encoder
from ...ports.retrieval.fusion import RankFusion
from ...ports.retrieval.retriever import Retriever
from ...ports.storage.index import VectorSearch
from ..fusion.reciprocal_rank import ReciprocalRank


def fuse(results, limit, policy: RankFusion = ReciprocalRank()):
    chunks: dict = {}
    rankings = []
    for result in results:
        keys = []
        for hit in result.hits:
            key = hit.chunk.key
            if chunks.setdefault(key, hit.chunk) != hit.chunk:
                raise ValueError("inconsistent_chunk_revision")
            keys.append(key)
        rankings.append(keys)
    return RetrievalResult(
        tuple(
            Hit(chunks[key], score, "rrf")
            for key, score in policy.rank(rankings, limit)
        )
    )


@dataclass
class HybridRetriever:
    retrievers: tuple[Retriever, ...]
    policy: RankFusion = ReciprocalRank()
    depth: int = 0

    async def retrieve(self, query) -> RetrievalResult:
        expanded = replace(query, top_k=max(query.top_k, self.depth))
        results = await asyncio.gather(*(r.retrieve(expanded) for r in self.retrievers))
        return fuse(results, query.top_k, self.policy)


@dataclass
class CombinedHybridRetriever:
    """Encode once per model and fuse all component rankings in one pass."""

    encoder: Encoder
    index: VectorSearch
    policy: RankFusion = ReciprocalRank()
    depth: int = 0

    async def retrieve(self, query) -> RetrievalResult:
        (vectors,) = await self.encoder.encode([query.text], query=True)
        expanded = replace(query, top_k=max(query.top_k, self.depth))
        rankings = await asyncio.gather(
            *(
                self.index.search(mode, vectors[mode], expanded)
                for mode in self.encoder.specification.representations
            )
        )
        return fuse(
            [RetrievalResult(tuple(hits)) for hits in rankings],
            query.top_k,
            self.policy,
        )
