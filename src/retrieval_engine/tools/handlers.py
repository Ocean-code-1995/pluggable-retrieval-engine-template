"""Coordinate discovery and execution for read-only knowledge tools."""

from collections.abc import Collection, Mapping
from typing import Any, Protocol, Required, TypedDict, Unpack

from retrieval_contracts.v1.base import Strict
from retrieval_contracts.v1.tools.evidence import AgentSearchResultV1, CatalogResultV1

from .definitions import TOOLS, Definition
from .evidence import project
from .permissions import permitted


class SearchArguments(TypedDict, total=False):
    """Describe keyword inputs for the semantic search convenience method."""

    query: Required[str]
    top_k: int
    source_id: str | None
    language: str | None
    filters: dict[str, str | int | bool]


class ReadOnlyClient(Protocol):
    """Limit agent integrations to capability discovery and knowledge reads."""

    async def read(self, name: str, args: Strict) -> dict[str, Any]:
        """Fetch the response envelope for one validated tool request."""
        ...

    async def info(self) -> dict[str, Any]:
        """Discover the operations permitted by the upstream service."""
        ...


class KnowledgeTools:
    """Share authorization, input validation and evidence limits across agents."""

    def __init__(
        self,
        client: ReadOnlyClient,
        enabled: Collection[str] | None = None,
        budget: int = 3000,
    ) -> None:
        """Bind a read-only client and local discovery and output limits."""
        self.client = client
        self.enabled = tuple(TOOLS) if enabled is None else enabled
        self.budget = budget

    async def available(self) -> dict[str, Definition]:
        """Intersect server capabilities with local switches and caller scopes."""
        info = await self.client.info()
        return permitted(info["scopes"], set(self.enabled) & set(info["tools"]))

    async def call(
        self, name: str, arguments: Mapping[str, object]
    ) -> AgentSearchResultV1 | CatalogResultV1:
        """Check availability again at execution and return bounded structured output."""
        allowed = await self.available()
        if name not in allowed:
            raise PermissionError("unavailable")
        tool = allowed[name]
        params = tool.input.model_validate(arguments)
        data = await self.client.read(name, params)
        return project(tool, data, self.budget)

    async def search_knowledge(
        self, **kwargs: Unpack[SearchArguments]
    ) -> AgentSearchResultV1:
        """Invoke semantic search through the same checks as named tool calls."""
        result = await self.call("search_knowledge", kwargs)
        if not isinstance(result, AgentSearchResultV1):
            raise TypeError("unexpected_search_result")
        return result
