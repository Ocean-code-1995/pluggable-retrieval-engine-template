from typing import Protocol

from ...domain.embeddings.specification import CompositeSpec, EmbeddingSpec

type DenseVector = list[float]
type SparseVector = dict[int, float]
type MultiVector = list[DenseVector]


class Described(Protocol):
    @property
    def specification(self) -> EmbeddingSpec | CompositeSpec: ...


class DenseEncoder(Described, Protocol):
    async def encode_dense_query(self, text: str) -> DenseVector: ...
    async def encode_dense_documents(self, texts: list[str]) -> list[DenseVector]: ...


class SparseEncoder(Described, Protocol):
    async def encode_sparse_query(self, text: str) -> SparseVector: ...
    async def encode_sparse_documents(self, texts: list[str]) -> list[SparseVector]: ...


class MultiVectorEncoder(Described, Protocol):
    async def encode_multivector_query(self, text: str) -> MultiVector: ...
    async def encode_multivector_documents(
        self, texts: list[str]
    ) -> list[MultiVector]: ...
