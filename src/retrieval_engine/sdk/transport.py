"""Share routing, connection options and error translation across SDK clients."""

from typing import Any, TypedDict
from urllib.parse import quote

import httpx
from httpx import AsyncBaseTransport, BaseTransport
from retrieval_contracts.v1.base import Strict


class QueryOptions(TypedDict, total=False):
    """Expose the optional query fields accepted by the v1 retrieval endpoint."""

    top_k: int
    filters: dict[str, str | int | bool]
    source_id: str | None


class ClientError(Exception):
    """Report a failed request without exposing the upstream response body."""

    def __init__(self, status: int) -> None:
        """Preserve the HTTP status as a machine-readable failure code."""
        self.status = status
        super().__init__(f"retrieval_failed_{status}")


def options(
    base_url: str,
    token: str | None,
    transport: BaseTransport | AsyncBaseTransport | None,
    timeout: float,
) -> dict[str, Any]:
    """Build client options with explicit credentials and environment isolation."""
    return dict(
        base_url=base_url.rstrip("/") + "/",
        timeout=timeout,
        transport=transport,
        trust_env=False,
        headers={"Authorization": "Bearer " + token} if token else {},
    )


def decode(response: httpx.Response) -> dict[str, Any]:
    """Decode a successful service envelope or raise a status-only error."""
    if not response.is_success:
        raise ClientError(response.status_code)
    data = response.json()
    if not isinstance(data, dict):
        raise ValueError("invalid_response")
    return data


def route(name: str, args: Strict) -> tuple[str, str, dict[str, Any]]:
    """Select the HTTP method, escaped path and arguments for a knowledge tool."""
    data = args.model_dump(exclude_none=True)
    if name == "search_knowledge":
        lang = data.pop("language", None)
        if lang:
            data["filters"]["language"] = lang
        return "POST", "v1/retrieve", dict(json=data)
    if name == "search_by_metadata":
        return "POST", "v1/search/metadata", dict(json=data)
    if name == "list_knowledge_sources":
        return "GET", "v1/knowledge-sources", dict(params=data)
    path, key = {
        "get_chunk": ("chunks/{}/", "chunk_id"),
        "get_neighboring_chunks": ("chunks/{}/neighbors", "chunk_id"),
        "get_document_metadata": ("documents/{}/metadata", "document_id"),
        "get_document_sections": ("documents/{}/sections", "document_id"),
    }[name]
    return (
        "GET",
        "v1/" + path.format(quote(data.pop(key), safe="")).rstrip("/"),
        dict(params=data),
    )
