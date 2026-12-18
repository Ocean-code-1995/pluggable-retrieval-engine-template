"""Pair each single-signal encoder capability with vector search."""

from dataclasses import dataclass

from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import RetrievalResult
from ...ports.embeddings.capabilities import (
    DenseEncoder,
    MultiVectorEncoder,
    SparseEncoder,
)
from ...ports.storage.index import VectorSearch


@dataclass
class DenseRetriever:
    """Search fixed-width embeddings for semantic similarity."""

    encoder: DenseEncoder
    index: VectorSearch

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Pass the dense query vector and original constraints to the index."""
        v = await self.encoder.encode_dense_query(query.text)
        return RetrievalResult(tuple(await self.index.search("dense", v, query)))


@dataclass
class SparseRetriever:
    """Search weighted token maps for lexical matches."""

    encoder: SparseEncoder
    index: VectorSearch

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Match the sparse query against the index's token weights."""
        v = await self.encoder.encode_sparse_query(query.text)
        return RetrievalResult(tuple(await self.index.search("sparse", v, query)))


@dataclass
class ColBERTRetriever:
    """Retrieve passages through token-level late interaction."""

    encoder: MultiVectorEncoder
    index: VectorSearch

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Search the multi-vector representation with the encoded query tokens."""
        v = await self.encoder.encode_multivector_query(query.text)
        return RetrievalResult(tuple(await self.index.search("multivector", v, query)))
