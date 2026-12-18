"""Import the transport only when the MCP command is selected."""

from pathlib import Path

from ..config.loading import load_mcp_settings


def run_server(
    profile: str | Path | None = None, env_file: str | Path | None = None
) -> None:
    """Load gateway settings and start the configured MCP transport."""
    settings = load_mcp_settings(profile, env_file=env_file)
    from ..adapters.integrations.mcp.server import create_server

    create_server(settings).run(transport=settings.server.transport)
