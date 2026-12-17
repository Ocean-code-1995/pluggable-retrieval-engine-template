from pydantic import Field, SecretStr

from .base import Section


class Grant(Section):
    token: SecretStr
    sources: tuple[str, ...]
    scopes: tuple[str, ...] = ("search", "chunks", "documents", "sources")


class API(Section):
    port: int = Field(default=8000, ge=1, le=65535)
    grants: dict[str, Grant] = {}
    cursor_key: SecretStr | None = None
    admin: bool = False
