"""Expose only the configured capability of a combined provider."""

from dataclasses import dataclass
from typing import Literal, cast

from ...domain.embeddings.specification import (
    CompositeSpec,
    DenseVector,
    EmbeddingSpec,
    MultiVector,
    SparseVector,
    Vector,
)
from ...ports.embeddings.combined import Encoder

type Representation = Literal["dense", "sparse", "multivector"]


@dataclass
class View:
    """Project a combined encoder onto one retrieval capability."""

    encoder: Encoder

    @property
    def specification(self) -> EmbeddingSpec | CompositeSpec:
        """Expose the wrapped encoder's full vector specification."""
        return self.encoder.specification

    async def select(
        self, name: Representation, texts: list[str], query: bool
    ) -> list[Vector]:
        """Select one configured mode from every encoded row."""
        if name not in self.specification.representations:
            raise ValueError("unsupported_mode")
        return [r[name] for r in await self.encoder.encode(texts, query=query)]


class Dense(View):
    """Adapt combined inference to dense-only consumers."""

    async def encode_dense_query(self, text: str) -> DenseVector:
        """Extract the single dense query vector."""
        return cast(DenseVector, (await self.select("dense", [text], True))[0])

    async def encode_dense_documents(self, texts: list[str]) -> list[DenseVector]:
        """Extract dense passage vectors in batch order."""
        return cast(list[DenseVector], await self.select("dense", texts, False))


class Sparse(View):
    """Adapt combined inference to sparse-only consumers."""

    async def encode_sparse_query(self, text: str) -> SparseVector:
        """Extract the weighted query token map."""
        return cast(SparseVector, (await self.select("sparse", [text], True))[0])

    async def encode_sparse_documents(self, texts: list[str]) -> list[SparseVector]:
        """Extract weighted token maps in passage order."""
        return cast(list[SparseVector], await self.select("sparse", texts, False))


class Multi(View):
    """Adapt combined inference to token-level retrieval."""

    async def encode_multivector_query(self, text: str) -> MultiVector:
        """Extract the query token matrix."""
        return cast(MultiVector, (await self.select("multivector", [text], True))[0])

    async def encode_multivector_documents(self, texts: list[str]) -> list[MultiVector]:
        """Return one token matrix per passage."""
        return cast(list[MultiVector], await self.select("multivector", texts, False))
