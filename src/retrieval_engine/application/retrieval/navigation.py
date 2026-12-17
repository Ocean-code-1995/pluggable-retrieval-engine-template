from ...domain.retrieval.scoring import matches


def visible(rows, sources, filters=None):
    return sorted(
        (c for c in rows if matches(c, sources, filters or {})),
        key=lambda c: (
            c.namespace,
            c.document_id,
            c.metadata.get("chunk_index") or 0,
            c.id,
        ),
    )


def lookup(rows, key, revision, citation):
    for c in rows:
        if c.id == key:
            if (
                revision
                and revision != c.source.get("revision")
                or citation
                and citation != c.citation
            ):
                raise ValueError("stale_revision")
            return c
    raise LookupError


def neighbors(rows, c, before, after):
    group = [
        x
        for x in rows
        if x.document_id == c.document_id
        and x.namespace == c.namespace
        and x.source.get("revision") == c.source.get("revision")
    ]
    positions = {x.metadata.get("chunk_index") for x in group}
    if None in positions or len(positions) != len(group):
        raise ValueError("ordering_unavailable")
    n = group.index(c)
    return group[max(0, n - before) : n + after + 1]


def sections(rows):
    seen = set()
    for c in rows:
        path = []
        for h in c.metadata.get("header_hierarchy", []):
            path.append((h["level"], h["text"]))
            if tuple(path) not in seen:
                seen.add(tuple(path))
                yield {
                    "section_id": str(len(seen)),
                    "heading": h["text"],
                    "level": h["level"],
                    "chunk_id": c.id,
                }
