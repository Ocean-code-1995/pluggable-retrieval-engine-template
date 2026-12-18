"""Expose source-scoped navigation with signed pagination cursors."""

import hmac
from collections.abc import Iterable, Sequence
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from retrieval_contracts.v1 import MetadataSearchV1

from ...application.retrieval.navigation import lookup, neighbors, sections, visible
from ...domain.documents.chunk import Chunk, digest
from ...domain.retrieval.result import Hit, RetrievalResult
from ..access import Principal, RequestEngine, engine, principal
from .retrieval import serialize

router = APIRouter()


def page(
    request: Request,
    user: Principal,
    rows: Sequence[object],
    limit: int,
    cursor: str | None,
    params: object,
) -> dict[str, object]:
    """Bind page offsets to caller permissions, request parameters and results."""
    binding = digest(
        [user.name, user.sources, user.scopes, request.url.path, params, rows]
    )

    def sign(n: int) -> str:
        """Sign one offset with the application key and current result binding."""
        return hmac.digest(
            request.app.state.key, f"{binding}:{n}".encode(), "sha256"
        ).hex()

    offset = 0
    if cursor:
        offset = int(cursor.split(".")[0])
        if offset < 0 or not hmac.compare_digest(
            cursor.encode(), f"{offset}.{sign(offset)}".encode()
        ):
            raise ValueError("invalid_cursor")
    end = offset + limit
    return {
        "results": rows[offset:end],
        "next_cursor": f"{end}.{sign(end)}" if end < len(rows) else None,
        "request_id": request.state.id,
    }


def hits(rows: Iterable[Chunk], request: Request) -> dict[str, Any]:
    """Serialize unscored navigation results in the retrieval envelope."""
    return serialize(
        RetrievalResult(tuple(Hit(x) for x in rows)), request.state.id
    ).model_dump(exclude_none=True)


@router.get("/v1/knowledge-sources", response_model=None)
async def sources(
    request: Request,
    limit: int = Query(10, ge=1, le=50),
    cursor: str | None = None,
    user: Principal = Depends(principal),
    e: RequestEngine = Depends(engine),
) -> dict[str, object]:
    """List visible connector names in stable order."""
    scope = user.require("sources")
    labels = sorted({x.namespace for x in visible(await e.index.scan(), scope)})
    return page(
        request, user, [dict(source_id=x, label=x) for x in labels], limit, cursor, {}
    )


@router.post("/v1/search/metadata", response_model=None)
async def metadata(
    request: Request,
    q: MetadataSearchV1,
    user: Principal = Depends(principal),
    e: RequestEngine = Depends(engine),
) -> dict[str, object]:
    """Browse authorized passages using configured metadata filters."""
    scope = user.require("search", q.source_id)
    e.search.validate(q.filters)
    rows = visible(await e.index.scan(), scope, q.filters)
    return page(
        request,
        user,
        hits(rows, request)["hits"],
        q.limit,
        q.cursor,
        [q.filters, q.source_id],
    )


@router.get("/v1/chunks/{id}", response_model=None)
async def chunk(
    request: Request,
    id: str,
    source_id: str,
    revision: str | None = None,
    citation_id: str | None = None,
    user: Principal = Depends(principal),
    e: RequestEngine = Depends(engine),
) -> dict[str, object]:
    """Fetch one passage and check optional revision and citation guards."""
    scope = user.require("chunks", source_id)
    rows = visible(await e.index.scan(), scope)
    return hits([lookup(rows, id, revision, citation_id)], request)


@router.get("/v1/chunks/{id}/neighbors", response_model=None)
async def around(
    request: Request,
    id: str,
    source_id: str,
    before: int = Query(1, ge=0, le=2),
    after: int = Query(1, ge=0, le=2),
    revision: str | None = None,
    citation_id: str | None = None,
    user: Principal = Depends(principal),
    e: RequestEngine = Depends(engine),
) -> dict[str, object]:
    """Fetch an ordered window from the same document revision."""
    scope = user.require("chunks", source_id)
    rows = visible(await e.index.scan(), scope)
    return hits(
        neighbors(rows, lookup(rows, id, revision, citation_id), before, after), request
    )


async def document(
    e: RequestEngine, user: Principal, id: str, source_id: str, revision: str | None
) -> list[Chunk]:
    """Resolve exactly one visible document revision for navigation."""
    scope = user.require("documents", source_id)
    rows = [
        c
        for c in visible(await e.index.scan(), scope)
        if c.document_id == id
        and (not revision or revision == c.source.get("revision"))
    ]
    if not rows:
        raise LookupError
    if len({c.source.get("revision") for c in rows}) > 1:
        raise ValueError("revision_required")
    return rows


@router.get("/v1/documents/{id}/metadata", response_model=None)
async def info(
    id: str,
    source_id: str,
    revision: str | None = None,
    user: Principal = Depends(principal),
    e: RequestEngine = Depends(engine),
) -> dict[str, object]:
    """Describe a document using its first visible passage."""
    c = (await document(e, user, id, source_id, revision))[0]
    return dict(
        document_id=id,
        source_id=source_id,
        revision=c.source.get("revision"),
        title=c.metadata.get("title"),
        language=c.metadata.get("language"),
    )


@router.get("/v1/documents/{id}/sections", response_model=None)
async def outline(
    request: Request,
    id: str,
    source_id: str,
    revision: str | None = None,
    limit: int = Query(10, ge=1, le=50),
    cursor: str | None = None,
    user: Principal = Depends(principal),
    e: RequestEngine = Depends(engine),
) -> dict[str, object]:
    """Page through headings anchored to their first visible passage."""
    rows = await document(e, user, id, source_id, revision)
    return page(
        request, user, list(sections(rows)), limit, cursor, [source_id, revision]
    )
