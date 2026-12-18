"""Project retrieval service responses into bounded agent-facing contracts."""

import secrets
from collections.abc import Callable
from typing import Any

import retrieval_contracts.v1 as v

from .definitions import Definition


def evidence(row: object) -> v.EvidenceV1:
    """Convert a ranked hit into citable evidence with a readable section path."""
    h = v.HitV1.model_validate(row)
    m = h.metadata
    source = v.EvidenceSourceV1(
        source_id=h.source.connector,
        document_id=h.document_id,
        revision=h.source.revision,
        title=m.title,
        language=m.language,
        page=m.page_number,
        section=" > ".join(x.text for x in m.header_hierarchy) or None,
    )

    return v.EvidenceV1(
        citation_id=h.citation_id,
        chunk_id=h.chunk_id,
        document_id=h.document_id,
        content=h.content,
        rank=h.rank,
        source=source,
    )


def project(
    definition: Definition,
    data: dict[str, Any],
    budget: int,
    counter: Callable[[str], int] = lambda t: len(t.encode()),
) -> v.CatalogResultV1 | v.AgentSearchResultV1:
    """Trim trailing records until the serialized tool envelope fits its budget."""
    rows = data.get("hits", data.get("results", [data]))
    cursor = data.get("next_cursor")
    meta = v.AgentResultMetadataV1(
        request_id=data.get("request_id") or secrets.token_hex(12),
        returned=0,
        truncated=bool(cursor),
        next_cursor=cursor,
    )
    output = definition.output.model_validate(
        dict(
            schema_version="1.0",
            status="success" if rows else "no_results",
            results=rows if definition.catalog else list(map(evidence, rows)),
            meta=meta,
        )
    )
    meta.returned = len(rows)
    while counter(output.model_dump_json()) > budget:
        if not output.results:
            raise ValueError("output_budget")
        output.results.pop()
        meta.returned -= 1
        meta.truncated = True
        meta.next_cursor = None
        if not output.results:
            output.status = "budget_exhausted"
    return output
