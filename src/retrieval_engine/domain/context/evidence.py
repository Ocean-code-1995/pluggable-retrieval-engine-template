"""Represent the output of generator context assembly."""

from dataclasses import dataclass


@dataclass
class Context:
    """Pair budgeted evidence text with citation targets and truncation status."""

    text: str
    citations: dict[str, dict[str, str]]
    token_count: int
    truncated: bool
