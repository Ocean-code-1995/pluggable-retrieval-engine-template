"""Define deployment limits shared by network embedding providers."""

from typing import Literal

from pydantic import AnyHttpUrl, PositiveFloat, PositiveInt, SecretStr

from .embedded import Model


class Network(Model):
    """Limit request size, response size and duration for network inference."""

    model: str
    revision: str
    dimension: int
    endpoint: AnyHttpUrl
    timeout_seconds: PositiveFloat = 30
    max_request_bytes: PositiveInt = 4 * 1024 * 1024
    max_response_bytes: PositiveInt = 16 * 1024 * 1024
    tokenizer: str | None = None


class Remote(Network):
    """Identify a remote embedding deployment with optional authentication."""

    runtime: Literal["remote"]
    provider: Literal["embedding_service"] = "embedding_service"
    api_key: SecretStr | None = None
