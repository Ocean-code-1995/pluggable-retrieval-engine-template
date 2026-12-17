from typing import Literal

from pydantic import AnyHttpUrl, Field, PositiveFloat, SecretStr, model_validator

from .base import Section
from .tools import ToolSettings


class Server(Section):
    transport: Literal["streamable-http", "stdio"] = "streamable-http"
    host: str = "127.0.0.1"
    port: int = Field(8080, ge=1, le=65535)


class Upstream(Section):
    base_url: AnyHttpUrl
    timeout: PositiveFloat = 30


class Auth(Section):
    issuer: AnyHttpUrl | None = None
    audience: AnyHttpUrl | None = None
    public_key: str | None = None
    upstream_tokens: dict[str, SecretStr] = {}
    token: SecretStr | None = None


class MCPServerSettings(ToolSettings):
    server: Server = Server()
    upstream: Upstream
    authentication: Auth

    @model_validator(mode="after")
    def guard(self):
        a = self.authentication
        if self.server.transport == "stdio":
            if not a.token or not a.token.get_secret_value().strip():
                raise ValueError("local token required")
        elif not (a.issuer and a.audience and a.public_key and a.upstream_tokens):
            raise ValueError("configure OAuth and delegation")
        if any(
            not secret.get_secret_value().strip()
            for secret in a.upstream_tokens.values()
        ):
            raise ValueError("Empty upstream credential")
        return self
