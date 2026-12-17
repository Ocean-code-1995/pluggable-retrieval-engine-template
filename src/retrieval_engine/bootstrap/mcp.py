"""Import the transport only when the MCP command is selected."""

from ..config.loading import load_mcp_settings


def run_server(profile=None, env_file=None):
    settings = load_mcp_settings(profile, env_file=env_file)
    from ..adapters.integrations.mcp.server import create_server

    create_server(settings).run(transport=settings.server.transport)
