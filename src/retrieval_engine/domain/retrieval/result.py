"""Represent ranked evidence independently of storage and transport."""

from dataclasses import dataclass

from ..documents.chunk import Chunk


@dataclass(frozen=True)
class Hit:
    """Pair a passage with its optional retrieval score and metric."""

    chunk: Chunk
    score: float | None = None
    metric: str | None = None


@dataclass(frozen=True)
class RetrievalResult:
    """Preserve the ordering produced by a retrieval strategy."""

    hits: tuple[Hit, ...]
