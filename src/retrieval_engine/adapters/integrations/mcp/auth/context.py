"""Bind each tool request to the current delegated upstream identity."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mcp.server.auth.middleware.auth_context import get_access_token

from .....tools.definitions import TOOLS

if TYPE_CHECKING:
    from retrieval_engine.config.mcp import MCPServerSettings


def credentials(settings: MCPServerSettings) -> tuple[str, list[str]]:
    """Resolve the caller's delegated token and allowed discovery tools."""
    a = settings.authentication
    if settings.server.transport == "stdio":
        token = a.token
        scopes = None
    else:
        access = get_access_token()
        if not access or not access.subject:
            raise PermissionError
        token = a.upstream_tokens.get(access.subject)
        scopes = access.scopes
    if not token:
        raise PermissionError
    switches = {str(k): v for k, v in settings.tools.items()}
    allowed = [
        name
        for name, d in TOOLS.items()
        if switches.get(name, True)
        and (scopes is None or "retrieval:" + d.scope in scopes)
    ]
    return token.get_secret_value(), allowed
