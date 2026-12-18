"""Expose the public query type and lazy engine entry point."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .domain.retrieval.query import RetrievalQuery as RetrievalQuery

if TYPE_CHECKING:
    from .bootstrap.engine import RetrievalEngine as RetrievalEngine


def __getattr__(name: str) -> type[RetrievalEngine]:
    """Load the engine on demand so query imports stay lightweight."""
    if name == "RetrievalEngine":
        from .bootstrap.engine import RetrievalEngine

        return RetrievalEngine
    raise AttributeError(name)
