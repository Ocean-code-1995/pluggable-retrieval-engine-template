import hmac

from fastapi import APIRouter, Depends, Query, Request
from retrieval_contracts.v1 import MetadataSearchV1

from ...application.retrieval.navigation import lookup, neighbors, sections, visible
from ...domain.documents.chunk import digest
from ...domain.retrieval.result import Hit, RetrievalResult
from ..access import engine, principal
from .retrieval import serialize

router = APIRouter()


def page(request, user, rows, limit, cursor, params):
    binding = digest(
        [user.name, user.sources, user.scopes, request.url.path, params, rows]
    )

    def sign(n):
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


def hits(rows, request):
    return serialize(
        RetrievalResult(tuple(Hit(x) for x in rows)), request.state.id
    ).model_dump(exclude_none=True)


@router.get("/v1/knowledge-sources")
async def sources(
    request: Request,
    limit: int = Query(10, ge=1, le=50),
    cursor: str | None = None,
    user=Depends(principal),
    e=Depends(engine),
):
    scope = user.require("sources")
    labels = sorted({x.namespace for x in visible(await e.index.scan(), scope)})
    return page(
        request, user, [dict(source_id=x, label=x) for x in labels], limit, cursor, {}
    )


@router.post("/v1/search/metadata")
async def metadata(
    request: Request, q: MetadataSearchV1, user=Depends(principal), e=Depends(engine)
):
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


@router.get("/v1/chunks/{id}")
async def chunk(
    request: Request,
    id: str,
    source_id: str,
    revision: str | None = None,
    citation_id: str | None = None,
    user=Depends(principal),
    e=Depends(engine),
):
    scope = user.require("chunks", source_id)
    rows = visible(await e.index.scan(), scope)
    return hits([lookup(rows, id, revision, citation_id)], request)


@router.get("/v1/chunks/{id}/neighbors")
async def around(
    request: Request,
    id: str,
    source_id: str,
    before: int = Query(1, ge=0, le=2),
    after: int = Query(1, ge=0, le=2),
    revision: str | None = None,
    citation_id: str | None = None,
    user=Depends(principal),
    e=Depends(engine),
):
    scope = user.require("chunks", source_id)
    rows = visible(await e.index.scan(), scope)
    return hits(
        neighbors(rows, lookup(rows, id, revision, citation_id), before, after), request
    )


async def document(e, user, id, source_id, revision):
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


@router.get("/v1/documents/{id}/metadata")
async def info(
    id: str,
    source_id: str,
    revision: str | None = None,
    user=Depends(principal),
    e=Depends(engine),
):
    c = (await document(e, user, id, source_id, revision))[0]
    return dict(
        document_id=id,
        source_id=source_id,
        revision=c.source.get("revision"),
        title=c.metadata.get("title"),
        language=c.metadata.get("language"),
    )


@router.get("/v1/documents/{id}/sections")
async def outline(
    request: Request,
    id: str,
    source_id: str,
    revision: str | None = None,
    limit: int = Query(10, ge=1, le=50),
    cursor: str | None = None,
    user=Depends(principal),
    e=Depends(engine),
):
    rows = await document(e, user, id, source_id, revision)
    return page(
        request, user, list(sections(rows)), limit, cursor, [source_id, revision]
    )
