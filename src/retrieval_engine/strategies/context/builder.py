from ...domain.context.evidence import Context


def build_context(result, budget, count=lambda t: len(t.encode()), markdown=False):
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
