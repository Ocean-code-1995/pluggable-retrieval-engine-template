from fastapi import APIRouter, Depends, HTTPException

from ...adapters.sources.files import records
from ...application.administration.duplicates import duplicates
from ..access import engine, principal

router = APIRouter()


def checked(id: str, user=Depends(principal), e=Depends(engine)):
    user.require("admin")
    if not e.settings.api.admin or "*" not in user.sources:
        raise HTTPException(403)
    if id != getattr(e.settings.index, "collection", "memory"):
        raise HTTPException(404)
    return e


@router.get("/v1/admin/indexes/{id}/stats")
async def stats(e=Depends(checked)):
    rows = await e.index.scan()
    return dict(
        metrics=e.metrics.snapshot(),
        documents=len({(c.namespace, c.document_id) for c in rows}),
        chunks=len(rows),
        duplicates=len(duplicates(rows)),
    )


@router.post("/v1/admin/indexes/{id}/dedup-preview")
async def preview(e=Depends(checked)):
    return {"duplicates": [c.id for c in duplicates(await e.index.scan())]}


@router.post("/v1/admin/indexes/{id}/dedup-apply")
async def apply(e=Depends(checked)):
    async with e.ingestion.lock:
        remove = {c.key for c in duplicates(await e.index.scan())}
        await e.index.write([], remove)
        return {"deleted": len(remove)}


@router.post("/v1/admin/indexes/{id}/rebuild")
async def rebuild(e=Depends(checked)):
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


@router.post("/v1/admin/indexes/{id}/rollback")
async def rollback(e=Depends(checked)):
    async with e.ingestion.lock:
        if not hasattr(e.index, "rollback"):
            raise HTTPException(409, "rollback_unavailable")
        return {"restored": await e.index.rollback()}
