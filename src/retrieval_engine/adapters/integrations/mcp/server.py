"""Construct the MCP gateway independently of the retrieval API process."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mcp.server.auth.settings import AuthSettings

from .auth.verifier import Verifier
from .capabilities.tools import RetrievalServer

if TYPE_CHECKING:
    from retrieval_engine.config.mcp import MCPServerSettings


def create_server(config: MCPServerSettings) -> RetrievalServer:
    """Configure local stdio or authenticated stateless HTTP transport."""
    if config.server.transport == "stdio":
        return RetrievalServer(config)
    a = config.authentication
    return RetrievalServer(
        config,
        host=config.server.host,
        port=config.server.port,
        stateless_http=True,
        json_response=True,
        streamable_http_path="/mcp",
        auth=AuthSettings(
            validate_token_resource=True,
            issuer_url=a.issuer,
            resource_server_url=a.audience,
            required_scopes=["retrieval:access"],
        ),
        token_verifier=Verifier(a),
    )
