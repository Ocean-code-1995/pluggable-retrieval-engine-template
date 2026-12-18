"""Scope SDK connection ownership to one MCP discovery or execution request."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from .....sdk import AsyncRetrievalClient
from .....tools import KnowledgeTools
from ..auth.context import credentials

if TYPE_CHECKING:
    from retrieval_engine.config.mcp import MCPServerSettings


@asynccontextmanager
async def registered_tools(
    settings: MCPServerSettings,
) -> AsyncIterator[KnowledgeTools]:
    """Yield a caller-scoped tool registry for the lifetime of one SDK client."""
    token, allowed = credentials(settings)
    async with AsyncRetrievalClient(
        str(settings.upstream.base_url), token=token, timeout=settings.upstream.timeout
    ) as client:
        yield KnowledgeTools(client, allowed, settings.budget)
