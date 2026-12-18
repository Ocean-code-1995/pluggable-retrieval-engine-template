"""Validate connection and collection options for persistent vector storage."""

from typing import Literal

from pydantic import Field, SecretStr

from ..base import Section


class Qdrant(Section):
    """Choose a Qdrant collection and local or network connection settings."""

    provider: Literal["qdrant"]
    path: str | None = None
    host: str = "localhost"
    port: int = Field(default=6333, ge=1, le=65535)
    collection: str = Field(default="documents", pattern="^[a-zA-Z0-9_-]+$")
    distance: Literal["cosine"] = "cosine"
    comparator: Literal["max_sim"] | None = None
    api_key: SecretStr | None = None
    https: bool = False
