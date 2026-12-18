"""Connect the inference boundary to a versioned external model service."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

import httpx
from httpx import AsyncBaseTransport

from ....domain.embeddings.specification import Vector

if TYPE_CHECKING:
    from retrieval_engine.config.embeddings.hosted import Hosted
    from retrieval_engine.config.embeddings.remote import Remote


class RemoteClient:
    """Send bounded JSON requests to a separately deployed embedding model."""

    def __init__(
        self, s: Remote | Hosted, transport: AsyncBaseTransport | None = None
    ) -> None:
        """Configure the endpoint, credentials and timeout for one client."""
        self.settings = s
        headers = (
            {"Authorization": "Bearer " + s.api_key.get_secret_value()}
            if s.api_key
            else {}
        )
        self.http = httpx.AsyncClient(
            base_url=str(s.endpoint).rstrip("/") + "/",
            headers=headers,
            timeout=s.timeout_seconds,
            transport=transport,
            trust_env=False,
        )

    async def request(self, path: str, payload: Mapping[str, object]) -> dict[str, Any]:
        """Post a bounded payload with retries for transient inference failures."""
        body = json.dumps(payload, ensure_ascii=False).encode()
        if len(body) > self.settings.max_request_bytes:
            raise ValueError("input_too_large")
        for attempt in range(3):
            try:
                async with self.http.stream(
                    "POST",
                    path,
                    content=body,
                    headers={"Content-Type": "application/json"},
                ) as response:
                    if response.status_code not in (429, 502, 503, 504) or attempt == 2:
                        response.raise_for_status()
                        data = bytearray()
                        async for part in response.aiter_bytes():
                            if len(data) + len(part) > self.settings.max_response_bytes:
                                raise ValueError("response_too_large")
                            data.extend(part)
                        decoded = json.loads(data)
                        if not isinstance(decoded, dict):
                            raise ValueError("invalid_response")
                        return decoded
            except httpx.TimeoutException:
                if attempt == 2:
                    raise
            await asyncio.sleep(0.1 * (2**attempt))

        raise RuntimeError("retry_exhausted")

    async def encode(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Verify the response model, revision and absence of truncation."""
        s = self.settings
        r = await self.request(
            "v1/embeddings",
            {
                "input": texts,
                "input_type": "query" if query else "document",
                "model": s.model,
                "revision": s.revision,
                "truncate": False,
                "max_tokens": s.max_tokens,
            },
        )
        if (
            r["model"] != s.model
            or r["revision"] != s.revision
            or r["truncated"] is not False
        ):
            raise ValueError("incompatible_response")
        return [{"dense": v} for v in r["vectors"]]

    async def close(self) -> None:
        """Release pooled HTTP connections."""
        await self.http.aclose()
