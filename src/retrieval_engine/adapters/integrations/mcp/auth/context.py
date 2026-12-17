from mcp.server.auth.middleware.auth_context import get_access_token

from .....tools.definitions import TOOLS


def credentials(settings):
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
    allowed = [
        name
        for name, d in TOOLS.items()
        if settings.tools.get(name, True)
        and (scopes is None or "retrieval:" + d.scope in scopes)
    ]
    return token.get_secret_value(), allowed
