"""Map shared knowledge handlers to MCP discovery and execution messages."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent, Tool, ToolAnnotations

from .registration import registered_tools

if TYPE_CHECKING:
    from retrieval_engine.config.mcp import MCPServerSettings


class RetrievalServer(FastMCP):
    """Expose authorized read-only retrieval operations through MCP."""

    def __init__(
        self,
        config: MCPServerSettings,
        **kwargs: Any,  # noqa: ANN401 - forward provider-specific options unchanged
    ) -> None:
        """Forward transport options to FastMCP and retain discovery settings."""
        self.config = config
        super().__init__("retrieval-engine", **kwargs)

    async def list_tools(self) -> list[Tool]:
        """Advertise only available tools with validated input and output schemas."""
        async with registered_tools(self.config) as handlers:
            entries = await handlers.available()
            return [
                Tool(
                    name=name,
                    description=d.description,
                    inputSchema=d.input.model_json_schema(),
                    outputSchema=d.output.model_json_schema(),
                    annotations=ToolAnnotations(
                        readOnlyHint=True, destructiveHint=False
                    ),
                )
                for name, d in entries.items()
            ]

    # The low-level MCP handler supports CallToolResult for structured errors,
    # but FastMCP annotates only its narrower default implementation.
    async def call_tool(self, name: str, arguments: dict[str, Any]) -> CallToolResult:  # type: ignore[override]
        """Execute a scoped request and hide internal errors from the caller."""
        try:
            async with registered_tools(self.config) as handlers:
                result = await handlers.call(name, arguments)
                return CallToolResult(
                    content=[TextContent(type="text", text=result.model_dump_json())],
                    structuredContent=result.model_dump(mode="json"),
                )
        except Exception:
            return CallToolResult(
                isError=True,
                content=[
                    TextContent(
                        type="text",
                        text="Tool unavailable, invalid request or retrieval failed.",
                    )
                ],
            )
