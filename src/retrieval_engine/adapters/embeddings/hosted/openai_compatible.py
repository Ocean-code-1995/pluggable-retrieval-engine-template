"""Translate hosted embedding responses into ordered engine batches."""

from __future__ import annotations

from typing import TYPE_CHECKING

from httpx import AsyncBaseTransport

from ....domain.embeddings.specification import Vector
from ..remote.client import RemoteClient

if TYPE_CHECKING:
    from retrieval_engine.config.embeddings.hosted import Hosted


class HostedClient(RemoteClient):
    """Adapt a hosted embeddings endpoint to the dense encoder interface."""

    def __init__(self, s: Hosted, transport: AsyncBaseTransport | None = None) -> None:
        """Select the configured tokenizer and prepare authenticated requests."""
        import tiktoken

        self.tokenizer = tiktoken.get_encoding(s.tokenizer)
        super().__init__(s, transport)

    async def encode(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Check input lengths and reconstruct batch order from response indices."""
        s = self.settings
        if any(len(self.tokenizer.encode_ordinary(x)) > s.max_tokens for x in texts):
            raise ValueError("token_limit_exceeded")
        r = await self.request(
            "embeddings", {"model": s.model, "input": texts, "encoding_format": "float"}
        )
        if r["model"] != s.model:
            raise ValueError("model_mismatch")
        data = sorted(r["data"], key=lambda x: x["index"])
        if [x["index"] for x in data] != list(range(len(texts))):
            raise ValueError("incomplete_response")
        return [{"dense": x["embedding"]} for x in data]
