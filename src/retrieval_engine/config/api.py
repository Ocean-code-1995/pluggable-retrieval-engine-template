"""Validate HTTP service settings before the API accepts traffic."""

from pydantic import Field, SecretStr

from .base import Section


class Grant(Section):
    """Bind a bearer credential to allowed operations and source namespaces."""

    token: SecretStr
    sources: tuple[str, ...]
    scopes: tuple[str, ...] = ("search", "chunks", "documents", "sources")


class API(Section):
    """Configure the HTTP listener, authorization grants and administrative access."""

    port: int = Field(default=8000, ge=1, le=65535)
    grants: dict[str, Grant] = {}
    cursor_key: SecretStr | None = None
    admin: bool = False
