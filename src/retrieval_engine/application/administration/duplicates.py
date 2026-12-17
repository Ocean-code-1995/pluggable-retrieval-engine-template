from ...domain.documents.chunk import digest


def duplicates(rows):
    seen = set()
    duplicates = []
    for c in sorted(rows, key=lambda c: c.key):
        identity = digest([c.namespace, c.document_id, c.source, c.metadata, c.content])
        if identity in seen:
            duplicates.append(c)
        seen.add(identity)
    return duplicates
