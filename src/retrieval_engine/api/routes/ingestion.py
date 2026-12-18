"""Authorize write requests and adapt validated batches for ingestion."""

from collections.abc import Sequence
from dataclasses import asdict
from typing import Any, TypedDict, Unpack

from fastapi import APIRouter, Depends, Header
from retrieval_contracts.v1 import (
    IngestChunksRequest,
    IngestDocumentsRequest,
    WriteResultV1,
)
from retrieval_contracts.v1.chunk import ChunkV1

from ...adapters.mappers.canonical import to_chunk, to_document
from ...adapters.mappers.legacy import legacy
from ...application.ingestion.ingest_documents import prepare_documents
from ..access import Principal, RequestEngine, engine, principal

router = APIRouter()


class WriteOptions(TypedDict, total=False):
    """Distinguish validation and revision-guarded replacement from upserts."""

    validate: bool
    replace: bool
    expected: str | None


async def submit(
    e: RequestEngine,
    user: Principal,
    records: Sequence[ChunkV1],
    **kw: Unpack[WriteOptions],
) -> WriteResultV1:
    """Authorize every connector before processing the batch and counting writes."""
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
    body: IngestChunksRequest,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> WriteResultV1:
    """Upsert prepared passages and report unchanged records."""
    return await submit(e, user, body.chunks)


@router.post("/v1/documents")
async def documents(
    body: IngestDocumentsRequest,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> WriteResultV1:
    """Split authorized documents before enforcing the passage batch limit."""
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
    body: IngestChunksRequest,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> WriteResultV1:
    """Validate and encode a batch without persisting it."""
    return await submit(e, user, body.chunks, validate=True)


@router.put("/v1/documents/{id}/chunks")
async def replace(
    id: str,
    body: IngestChunksRequest,
    if_match: str | None = Header(None),
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> WriteResultV1:
    """Replace a single document subject to the supplied prior revision."""
    if any(c.document_id != id for c in body.chunks):
        raise ValueError("document_mismatch")
    return await submit(e, user, body.chunks, replace=True, expected=if_match)


@router.delete("/v1/documents/{id}", response_model=None)
async def delete_document(
    id: str,
    source_id: str,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> dict[str, int]:
    """Remove all passages of a document within one authorized source."""
    user.require("write", source_id)
    return {"deleted": await e.ingestion.delete(source_id, id, True)}


@router.delete("/v1/chunks/{id}", response_model=None)
async def delete_chunk(
    id: str,
    source_id: str,
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> dict[str, int]:
    """Remove one passage within an authorized source."""
    user.require("write", source_id)
    return {"deleted": await e.ingestion.delete(source_id, id)}


@router.post("/upload", response_model=None)
async def upload(
    body: dict[str, Any],
    e: RequestEngine = Depends(engine),
    user: Principal = Depends(principal),
) -> dict[str, object]:
    """Convert unversioned upload records into a validated ingestion batch."""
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
