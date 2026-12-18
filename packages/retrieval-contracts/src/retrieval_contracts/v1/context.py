"""Describe generator input independently of the model consuming it."""

from .base import Versioned


class GenerationContextV1(Versioned):
    """Return assembled evidence with citation targets and budget usage."""

    text: str
    citations: dict[str, dict[str, str]]
    token_count: int
    truncated: bool
