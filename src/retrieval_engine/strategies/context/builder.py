"""Assemble generator input from ranked retrieval results and citation keys."""

from collections.abc import Callable

from ...domain.context.evidence import Context
from ...domain.retrieval.result import RetrievalResult


def build_context(
    result: RetrievalResult,
    budget: int,
    count: Callable[[str], int] = lambda t: len(t.encode()),
    markdown: bool = False,
) -> Context:
    """Pack distinct cited passages into a budget, skipping oversized candidates.

    The counter measures the complete assembled text including citation
    markers and separators. By default the budget counts UTF-8 bytes.
    """
    text = ""
    citations = {}
    seen = set()
    truncated = False
    for hit in result.hits:
        c = hit.chunk
        if c.content in seen:
            continue
        label = c.citation
        marker = f"**[{label}]**" if markdown else f"[{label}]"
        candidate = (text + "\n\n" if text else "") + marker + " " + c.content
        if count(candidate) > budget:
            truncated = True
            continue
        seen.add(c.content)
        text = candidate
        citations[label] = {
            "source_id": c.namespace,
            "document_id": c.document_id,
            "chunk_id": c.id,
        }
    return Context(text, citations, count(text), truncated)
