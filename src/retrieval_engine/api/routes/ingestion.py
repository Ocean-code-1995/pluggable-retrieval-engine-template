from dataclasses import asdict

from fastapi import APIRouter, Depends, Header
from retrieval_contracts.v1 import (
    IngestChunksRequest,
    IngestDocumentsRequest,
    WriteResultV1,
)

from ...adapters.mappers.canonical import to_chunk, to_document
from ...adapters.mappers.legacy import legacy
from ...application.ingestion.ingest_documents import prepare_documents
from ..access import engine, principal

router = APIRouter()


async def submit(e, user, records, **kw):
    for x in records:
        user.require("write", x.source.connector)
    if len(records) > 500:
        raise ValueError("batch_limit")
    with e.metrics.stage("validation" if kw.get("validate") else "ingestion"):
        result = await e.ingestion.execute([to_chunk(x) for x in records], **kw)
        e.metrics.counts["acknowledged"] += result.acknowledged
        return WriteResultV1(**asdict(result))


@router.post("/v1/chunks")
async def ingest(
    body: IngestChunksRequest, e=Depends(engine), user=Depends(principal)
) -> WriteResultV1:
    return await submit(e, user, body.chunks)


@router.post("/v1/documents")
async def documents(
    body: IngestDocumentsRequest, e=Depends(engine), user=Depends(principal)
) -> WriteResultV1:
    for doc in body.documents:
        user.require("write", doc.source.connector)
    chunks = list(prepare_documents(map(to_document, body.documents), e.splitter))
    if len(chunks) > 500:
        raise ValueError("batch_limit")
    with e.metrics.stage("ingestion"):
        result = await e.ingestion.execute(chunks)
        e.metrics.counts["acknowledged"] += result.acknowledged
        return WriteResultV1(**asdict(result))


@router.post("/v1/ingestions/validate")
async def validate(
    body: IngestChunksRequest, e=Depends(engine), user=Depends(principal)
) -> WriteResultV1:
    return await submit(e, user, body.chunks, validate=True)


@router.put("/v1/documents/{id}/chunks")
async def replace(
    id: str,
    body: IngestChunksRequest,
    if_match: str | None = Header(None),
    e=Depends(engine),
    user=Depends(principal),
) -> WriteResultV1:
    if any(c.document_id != id for c in body.chunks):
        raise ValueError("document_mismatch")
    return await submit(e, user, body.chunks, replace=True, expected=if_match)


@router.delete("/v1/documents/{id}")
async def delete_document(
    id: str, source_id: str, e=Depends(engine), user=Depends(principal)
):
    user.require("write", source_id)
    return {"deleted": await e.ingestion.delete(source_id, id, True)}


@router.delete("/v1/chunks/{id}")
async def delete_chunk(
    id: str, source_id: str, e=Depends(engine), user=Depends(principal)
):
    user.require("write", source_id)
    return {"deleted": await e.ingestion.delete(source_id, id)}


@router.post("/upload")
async def upload(body: dict, e=Depends(engine), user=Depends(principal)):
    user.require("write", "legacy")
    docs = body.get("docs")
    if not isinstance(docs, list) or not 1 <= len(docs) <= 500:
        raise ValueError("invalid_docs")
    ids = body.get("ids")
    if ids is None:
        ids = [None] * len(docs)
    if not isinstance(ids, list) or len(ids) != len(docs):
        raise ValueError("invalid_ids")
    try:
        records = [legacy(x, i) for x, i in zip(docs, ids, strict=True)]
    except (TypeError, KeyError, AttributeError):
        raise ValueError("invalid_docs") from None
    result = await submit(e, user, records)
    return {"inserted": result.acknowledged, "ids": result.ids}
