"""Expose each representation independently to single-signal retrievers."""

from typing import Protocol

from ...domain.embeddings.specification import CompositeSpec, EmbeddingSpec
from ...domain.embeddings.specification import DenseVector as DenseVector
from ...domain.embeddings.specification import MultiVector as MultiVector
from ...domain.embeddings.specification import SparseVector as SparseVector


class Described(Protocol):
    """Describe the vector space shared by query and document encodings."""

    @property
    def specification(self) -> EmbeddingSpec | CompositeSpec:
        """Return the active embedding specification for compatibility checks."""
        ...


class DenseEncoder(Described, Protocol):
    """Provide fixed-width vectors for semantic similarity search."""

    async def encode_dense_query(self, text: str) -> DenseVector:
        """Embed one search string in query mode."""
        ...

    async def encode_dense_documents(self, texts: list[str]) -> list[DenseVector]:
        """Embed passage texts in input order for dense indexing."""
        ...


class SparseEncoder(Described, Protocol):
    """Provide weighted token maps for lexical matching."""

    async def encode_sparse_query(self, text: str) -> SparseVector:
        """Encode a query as token identifiers and weights."""
        ...

    async def encode_sparse_documents(self, texts: list[str]) -> list[SparseVector]:
        """Return one sparse token map per input passage."""
        ...


class MultiVectorEncoder(Described, Protocol):
    """Provide sequences of token vectors for late interaction."""

    async def encode_multivector_query(self, text: str) -> MultiVector:
        """Encode query tokens for MaxSim comparisons."""
        ...

    async def encode_multivector_documents(self, texts: list[str]) -> list[MultiVector]:
        """Encode each passage as its own sequence of token vectors."""
        ...
