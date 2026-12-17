from dataclasses import dataclass

from ...domain.retrieval.result import RetrievalResult
from ...ports.embeddings.capabilities import (
    DenseEncoder,
    MultiVectorEncoder,
    SparseEncoder,
)
from ...ports.storage.index import VectorSearch


@dataclass
class DenseRetriever:
    encoder: DenseEncoder
    index: VectorSearch

    async def retrieve(self, query) -> RetrievalResult:
        v = await self.encoder.encode_dense_query(query.text)
        return RetrievalResult(tuple(await self.index.search("dense", v, query)))


@dataclass
class SparseRetriever:
    encoder: SparseEncoder
    index: VectorSearch

    async def retrieve(self, query) -> RetrievalResult:
        v = await self.encoder.encode_sparse_query(query.text)
        return RetrievalResult(tuple(await self.index.search("sparse", v, query)))


@dataclass
class ColBERTRetriever:
    encoder: MultiVectorEncoder
    index: VectorSearch

    async def retrieve(self, query) -> RetrievalResult:
        v = await self.encoder.encode_multivector_query(query.text)
        return RetrievalResult(tuple(await self.index.search("multivector", v, query)))
