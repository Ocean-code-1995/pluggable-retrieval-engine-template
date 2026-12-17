from typing import Protocol

from ...domain.embeddings.specification import CompositeSpec, EmbeddingSpec, Vector


class Encoder(Protocol):
    @property
    def specification(self) -> EmbeddingSpec | CompositeSpec: ...
    async def encode(
        self, texts: list[str], *, query: bool
    ) -> list[dict[str, Vector]]: ...
    async def close(self) -> None: ...
