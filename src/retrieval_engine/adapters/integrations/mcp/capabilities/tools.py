from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent, Tool, ToolAnnotations

from .registration import registered_tools


class RetrievalServer(FastMCP):
    def __init__(self, config, **kwargs):
        self.config = config
        super().__init__("retrieval-engine", **kwargs)

    async def list_tools(self):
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

    async def call_tool(self, name, arguments):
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
