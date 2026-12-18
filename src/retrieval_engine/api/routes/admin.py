"""Guard maintenance operations on the configured index."""

from fastapi import APIRouter, Depends, HTTPException

from ...adapters.sources.files import records
from ...application.administration.duplicates import duplicates
from ..access import Principal, RequestEngine, engine, principal

router = APIRouter()


def checked(
    id: str, user: Principal = Depends(principal), e: RequestEngine = Depends(engine)
) -> RequestEngine:
    """Require global administrative access and the active index name."""
    user.require("admin")
    if not e.settings.api.admin or "*" not in user.sources:
        raise HTTPException(403)
    if id != getattr(e.settings.index, "collection", "memory"):
        raise HTTPException(404)
    return e


@router.get("/v1/admin/indexes/{id}/stats", response_model=None)
async def stats(e: RequestEngine = Depends(checked)) -> dict[str, object]:
    """Summarize index contents and request counters."""
    rows = await e.index.scan()
    return dict(
        metrics=e.metrics.snapshot(),
        documents=len({(c.namespace, c.document_id) for c in rows}),
        chunks=len(rows),
        duplicates=len(duplicates(rows)),
    )


@router.post("/v1/admin/indexes/{id}/dedup-preview", response_model=None)
async def preview(e: RequestEngine = Depends(checked)) -> dict[str, list[str]]:
    """List duplicate passage IDs without modifying storage."""
    return {"duplicates": [c.id for c in duplicates(await e.index.scan())]}


@router.post("/v1/admin/indexes/{id}/dedup-apply", response_model=None)
async def apply(e: RequestEngine = Depends(checked)) -> dict[str, int]:
    """Remove exact duplicates under the shared ingestion lock."""
    async with e.ingestion.lock:
        remove = {c.key for c in duplicates(await e.index.scan())}
        await e.index.write([], remove)
        return {"deleted": len(remove)}


@router.post("/v1/admin/indexes/{id}/rebuild", response_model=None)
async def rebuild(e: RequestEngine = Depends(checked)) -> dict[str, int]:
    """Validate and encode a configured snapshot before rebuilding the index."""
    path = e.settings.ingestion.rebuild_file
    if not path or not hasattr(e.index, "rebuild"):
        raise HTTPException(409, "rebuild_unavailable")
    async with e.ingestion.lock:
        chunks = list(records(path))
        if not chunks or len({c.key for c in chunks}) != len(chunks):
            raise ValueError("invalid_snapshot")
        prepared = await e.ingestion.indexing.prepare(chunks)
        await e.index.rebuild(prepared)
        return {"indexed": len(chunks)}


@router.post("/v1/admin/indexes/{id}/rollback", response_model=None)
async def rollback(e: RequestEngine = Depends(checked)) -> dict[str, int]:
    """Restore the previous snapshot when the backend supports rollback."""
    async with e.ingestion.lock:
        if not hasattr(e.index, "rollback"):
            raise HTTPException(409, "rollback_unavailable")
        return {"restored": await e.index.rollback()}
