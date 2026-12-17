from typing import Protocol

from ...domain.context.evidence import Context
from ...domain.retrieval.result import RetrievalResult


class ContextBuilder(Protocol):
    def __call__(self, result: RetrievalResult, budget: int) -> Context: ...
