"""Access the retrieval REST interface from asynchronous applications."""

from typing import Any, Self, Unpack

import httpx
from httpx import AsyncBaseTransport
from retrieval_contracts.v1 import (
    IngestChunksRequest,
    RetrievalQueryV1,
    RetrievalResultV1,
    WriteResultV1,
)
from retrieval_contracts.v1.base import Strict
from retrieval_contracts.v1.chunk import ChunkV1

from .transport import QueryOptions, decode, options, route


class AsyncRetrievalClient:
    """Manage asynchronous HTTP connections for retrieval and ingestion."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8000",
        *,
        token: str | None = None,
        transport: AsyncBaseTransport | None = None,
        timeout: float = 30,
    ) -> None:
        """Configure the service URL, optional credential, transport and timeout."""
        self.http = httpx.AsyncClient(**options(base_url, token, transport, timeout))

    async def __aenter__(self) -> Self:
        """Return the client for use within a managed session."""
        return self

    async def __aexit__(self, *args: object) -> None:
        """Close the session's connection pool on exit."""
        await self.http.aclose()

    async def request(
        self,
        method: str,
        path: str,
        **kwargs: Any,  # noqa: ANN401 - forward provider-specific options unchanged
    ) -> dict[str, Any]:
        """Send an HTTP request with caller options and decode the JSON envelope."""
        return decode(await self.http.request(method, path, **kwargs))

    async def read(self, name: str, args: Strict) -> dict[str, Any]:
        """Translate a validated knowledge tool input into a read-only request."""
        method, path, options = route(name, args)
        return await self.request(method, path, **options)

    async def info(self) -> dict[str, Any]:
        """Discover available representations, tools and caller scopes."""
        return await self.request("GET", "v1/info")

    async def retrieve(
        self, query: str, **kwargs: Unpack[QueryOptions]
    ) -> RetrievalResultV1:
        """Search for ranked passages with optional filters and source restrictions.

        Returns:
            Ordered evidence with citations and the server request identifier.

        Raises:
            ClientError: If the service returns an unsuccessful HTTP status.
        """
        request = RetrievalQueryV1(query=query, **kwargs)
        return RetrievalResultV1.model_validate(
            await self.request(
                "POST", "v1/retrieve", json=request.model_dump(exclude_unset=True)
            )
        )

    async def ingest(
        self, chunks: list[ChunkV1] | list[dict[str, object]]
    ) -> WriteResultV1:
        """Submit prepared passages and validate the write receipt."""
        batch = IngestChunksRequest.model_validate({"chunks": chunks})
        return WriteResultV1.model_validate(
            await self.request(
                "POST", "v1/chunks", json=batch.model_dump(exclude_none=True)
            )
        )

    async def upload(
        self,
        docs: list[dict[str, object]],
        ids: list[str] | None = None,
        use_safety_net: bool = False,
    ) -> dict[str, Any]:
        """Submit unversioned records through the compatibility upload endpoint."""
        return await self.request(
            "POST",
            "upload",
            json=dict(docs=docs, ids=ids, use_safety_net=use_safety_net),
        )
