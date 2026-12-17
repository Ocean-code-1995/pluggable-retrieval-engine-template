from dataclasses import dataclass


@dataclass
class Context:
    text: str
    citations: dict
    token_count: int
    truncated: bool
