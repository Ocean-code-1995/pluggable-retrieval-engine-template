from .base import Versioned


class GenerationContextV1(Versioned):
    text: str
    citations: dict[str, dict[str, str]]
    token_count: int
    truncated: bool
