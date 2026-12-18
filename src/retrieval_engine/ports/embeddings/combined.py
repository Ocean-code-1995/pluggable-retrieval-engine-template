"""Define batched inference for indexing and shared-query retrieval."""

from typing import Protocol

from ...domain.embeddings.specification import CompositeSpec, EmbeddingSpec, Vector


class Encoder(Protocol):
    """Supply multiple representations from one logical encoding operation."""

    @property
    def specification(self) -> EmbeddingSpec | CompositeSpec:
        """Describe available modes, dimensions and model revisions."""
        ...

    async def encode(self, texts: list[str], *, query: bool) -> list[dict[str, Vector]]:
        """Encode texts in order with one named vector map per input.

        Args:
            texts: Query strings or passages in batch order.
            query: Select query preprocessing instead of document preprocessing.
        """
        ...

    async def close(self) -> None:
        """Release inference resources owned by the encoder."""
        ...
