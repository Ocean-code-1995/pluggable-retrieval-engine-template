"""Authenticate HTTP callers before exposing retrieval capabilities."""

from __future__ import annotations

from typing import TYPE_CHECKING

import jwt
from mcp.server.auth.provider import AccessToken

if TYPE_CHECKING:
    from retrieval_engine.config.mcp import Auth


class Verifier:
    """Validate MCP access tokens before delegating upstream requests."""

    def __init__(self, auth: Auth) -> None:
        """Bind the expected issuer, audience and subject credential mapping."""
        self.auth = auth

    async def verify_token(self, token: str) -> AccessToken | None:
        """Verify required claims and return access only for mapped subjects."""
        try:
            a = self.auth
            if not a.public_key:
                return None
            claims = jwt.decode(
                token,
                a.public_key,
                algorithms=["RS256"],
                audience=str(a.audience),
                issuer=str(a.issuer),
                options={"require": ["exp", "sub", "client_id", "scope"]},
            )
            if claims["sub"] not in a.upstream_tokens:
                return None
            return AccessToken(
                token=token,
                client_id=claims["client_id"],
                subject=claims["sub"],
                scopes=claims["scope"].split(),
                expires_at=claims["exp"],
                resource=str(a.audience),
            )
        except (jwt.PyJWTError, ValueError, TypeError, AttributeError):
            return None
