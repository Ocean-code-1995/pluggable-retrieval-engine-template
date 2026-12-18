"""Translate HTTP queries into domain searches and serialize ranked evidence."""

from dataclasses import asdict
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from retrieval_contracts.v1 import (
    ChunkMetadataV1,
    GenerationContextV1,
    HitV1,
    RetrievalQueryV1,
    RetrievalResultV1,
    SourceV1,
)

from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import RetrievalResult
from ...strategies.context.builder import build_context
from ..access import Principal, RequestEngine, engine, principal

router = APIRouter()


async def search(
    q: RetrievalQueryV1, e: RequestEngine, user: Principal
) -> RetrievalResult:
    """Apply source authorization and the profile's default result count."""
    sources = user.require("search", q.source_id)
    limit = (
        q.top_k if "top_k" in q.model_fields_set else e.settings.search.default_top_k
    )
    return await e.retrieve(RetrievalQuery(q.query, limit, q.filters, sources))


def serialize(result: RetrievalResult, request_id: str) -> RetrievalResultV1:
    """Attach ranks, citations and request identity to domain hits."""
    return RetrievalResultV1(
        schema_version="1.0",
        request_id=request_id,
        hits=[
            HitV1(
                chunk_id=h.chunk.id,
                citation_id=h.chunk.citation,
                document_id=h.chunk.document_id,
                content=h.chunk.content,
                metadata=ChunkMetadataV1.model_validate(h.chunk.metadata),
                source=SourceV1.model_validate(h.chunk.source),
                rank=i,
                score=h.score,
                metric=h.metric,
                higher_is_better=True if h.metric else None,
            )
            for i, h in enumerate(result.hits, 1)
        ],
    )


@router.post("/v1/retrieve", response_model_exclude_none=True)
async def retrieve(
    q: RetrievalQueryV1,
    request: Request,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> RetrievalResultV1:
    """Return ranked evidence for an authorized query."""
    return serialize(await search(q, e, user), request.state.id)


@router.post("/v1/context")
async def context(
    q: RetrievalQueryV1,
    budget: int = Query(3000, ge=1, le=64000),
    markdown: bool = False,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> GenerationContextV1:
    """Pack authorized search hits into a bounded generator context."""
    return GenerationContextV1(
        schema_version="1.0",
        **asdict(build_context(await search(q, e, user), budget, markdown=markdown)),
    )


@router.post("/retrieve", response_model=None)
async def legacy(
    q: dict[str, Any],
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> dict[str, object]:
    """Map the compatibility query format to the versioned search operation."""
    result = await search(
        RetrievalQueryV1(
            query=q.get("query", ""), top_k=q.get("k", 5), filters=q.get("filt") or {}
        ),
        e,
        user,
    )
    return {
        "docs": [
            {
                "id": h.chunk.id,
                "page_content": h.chunk.content,
                "metadata": h.chunk.metadata,
                "score": h.score if q.get("similarity_scores") else None,
            }
            for h in result.hits
        ]
    }
