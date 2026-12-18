"""Specify how ranked evidence becomes a generator prompt fragment."""

from typing import Protocol

from ...domain.context.evidence import Context
from ...domain.retrieval.result import RetrievalResult


class ContextBuilder(Protocol):
    """Allow applications to supply their own context assembly policy."""

    def __call__(self, result: RetrievalResult, budget: int) -> Context:
        """Assemble cited text within the caller's budget."""
        ...
