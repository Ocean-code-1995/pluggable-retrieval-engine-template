from dataclasses import dataclass

from ..documents.chunk import Chunk


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float | None = None
    metric: str | None = None


@dataclass(frozen=True)
class RetrievalResult:
    hits: tuple[Hit, ...]
