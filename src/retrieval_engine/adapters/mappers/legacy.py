from retrieval_contracts.v1 import ChunkMetadataV1, ChunkV1, SourceV1

from ...domain.documents.chunk import digest


def legacy(record, key=None):
    if "schema_version" in record:
        raise ValueError("versioned_record")
    key = key or record.get("id")
    meta = dict(record.get("metadata", {}))
    if isinstance(meta.get("header_hierarchy"), str):
        meta["header_hierarchy"] = [
            {"level": i, "text": s.strip()}
            for i, s in enumerate(meta["header_hierarchy"].split(">"), 1)
        ]
    text = record["page_content"]
    name = meta.get("document") or meta.get("source") or key or digest(text)
    doc = digest(name)[:32]
    return ChunkV1(
        schema_version="1.0",
        id=key or digest([doc, meta, text])[:32],
        document_id=doc,
        page_content=text,
        metadata=ChunkMetadataV1.model_validate(meta),
        source=SourceV1(connector="legacy", external_id=str(name)),
    )
