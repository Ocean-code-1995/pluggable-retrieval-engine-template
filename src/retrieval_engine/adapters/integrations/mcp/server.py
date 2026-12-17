from mcp.server.auth.settings import AuthSettings

from .auth.verifier import Verifier
from .capabilities.tools import RetrievalServer


def create_server(config):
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
