"""Validate provider credentials and tokenizer selection for hosted inference."""

from typing import Literal, Self

from pydantic import SecretStr, model_validator

from .remote import Network


class Hosted(Network):
    """Configure a credentialed hosted embedding service."""

    runtime: Literal["hosted"]
    provider: Literal["openai_compatible"] = "openai_compatible"
    api_key: SecretStr
    tokenizer: str

    @model_validator(mode="after")
    def check(self) -> Self:
        """Require a nonempty credential and HTTPS for hosted requests."""
        if (
            not self.api_key.get_secret_value().strip()
            or self.endpoint.scheme != "https"
        ):
            raise ValueError("Hosted inference requires HTTPS and credentials")
        return self
