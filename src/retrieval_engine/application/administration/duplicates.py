"""Identify redundant index entries for preview and removal operations."""

from collections.abc import Iterable

from ...domain.documents.chunk import Chunk, digest


def duplicates(rows: Iterable[Chunk]) -> list[Chunk]:
    """Find identical document passages, retaining the lowest storage key."""
    seen = set()
    duplicates = []
    for c in sorted(rows, key=lambda c: c.key):
        identity = digest([c.namespace, c.document_id, c.source, c.metadata, c.content])
        if identity in seen:
            duplicates.append(c)
        seen.add(identity)
    return duplicates
