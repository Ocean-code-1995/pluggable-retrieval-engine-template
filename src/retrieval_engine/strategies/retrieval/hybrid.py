"""Combine independent retrieval signals before applying the final cutoff."""

import asyncio
from collections.abc import Iterable
from dataclasses import dataclass, replace

from ...domain.documents.chunk import Chunk
from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import Hit, RetrievalResult
from ...ports.embeddings.combined import Encoder
from ...ports.retrieval.fusion import RankFusion
from ...ports.retrieval.retriever import Retriever
from ...ports.storage.index import VectorSearch
from ..fusion.reciprocal_rank import ReciprocalRank


def fuse(
    results: Iterable[RetrievalResult],
    limit: int,
    policy: RankFusion = ReciprocalRank(),
) -> RetrievalResult:
    """Reconcile hits by storage key and reject conflicting passage revisions."""
    chunks: dict[str, Chunk] = {}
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
    """Run independent retrievers concurrently and fuse their candidate lists."""

    retrievers: tuple[Retriever, ...]
    policy: RankFusion = ReciprocalRank()
    depth: int = 0

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Expand each search to candidate depth and trim the fused ranking."""
        expanded = replace(query, top_k=max(query.top_k, self.depth))
        results = await asyncio.gather(*(r.retrieve(expanded) for r in self.retrievers))
        return fuse(results, query.top_k, self.policy)


@dataclass
class CombinedHybridRetriever:
    """Encode once per model and fuse all component rankings in one pass.

    A shared encoder returns all configured signals for the query. The
    index may route each signal to a separate store. Candidate depth
    expands each search independently of the final result limit.
    """

    encoder: Encoder
    index: VectorSearch
    policy: RankFusion = ReciprocalRank()
    depth: int = 0

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Search all declared modes with the same scope and candidate limit."""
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
