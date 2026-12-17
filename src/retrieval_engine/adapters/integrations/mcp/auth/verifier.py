import jwt
from mcp.server.auth.provider import AccessToken


class Verifier:
    def __init__(self, auth):
        self.auth = auth

    async def verify_token(self, token):
        try:
            a = self.auth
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
