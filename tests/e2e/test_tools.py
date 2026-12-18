"""Exercise discovery, navigation and access controls through the SDK."""

from typing import Any

import httpx
import pytest
from retrieval_contracts.v1 import AgentSearchResultV1, DocumentInfoV1, SourceInfoV1

from retrieval_engine import RetrievalEngine
from retrieval_engine.api.app import create_app
from retrieval_engine.sdk import AsyncRetrievalClient
from retrieval_engine.sdk.transport import ClientError
from retrieval_engine.tools import KnowledgeTools
from retrieval_engine.tools.definitions import TOOLS


@pytest.mark.parametrize("storage", [{}, dict(provider="qdrant", host=":memory:")])
async def test_catalog(rows: list[dict[str, Any]], storage: dict[str, str]) -> None:
    """Exercise the knowledge tool catalog with each supported storage adapter."""
    app = create_app(
        lambda: RetrievalEngine.from_config(
            "configurations/local.yaml", overrides={"index": storage}
        )
    )
    async with (
        app.router.lifespan_context(app),
        AsyncRetrievalClient(transport=httpx.ASGITransport(app=app)) as client,
    ):
        assert (await client.ingest(rows)).acknowledged == 3
        assert (await client.ingest(rows)).unchanged == 3
        tools = KnowledgeTools(client)
        assert len(await tools.available()) == len(TOOLS) == 7
        assert (
            await tools.search_knowledge(query="unknownword")
        ).status == "no_results"
        result = await tools.search_knowledge(query="hours", top_k=1)
        hit = result.results[0]
        assert hit.chunk_id == "c0"
        ref = dict(chunk_id="c0", source_id="library", citation_id=hit.citation_id)
        direct = await tools.call("get_chunk", ref)
        assert isinstance(direct, AgentSearchResultV1)
        assert direct.results[0].content == hit.content
        assert len((await tools.call("get_neighboring_chunks", ref)).results) == 2
        doc = dict(document_id="guide", source_id="library")
        metadata = (await tools.call("get_document_metadata", doc)).results[0]
        assert (
            isinstance(metadata, DocumentInfoV1) and metadata.title == "Library guide"
        )
        assert len((await tools.call("get_document_sections", doc)).results) == 3
        source = (await tools.call("list_knowledge_sources", {})).results[0]
        assert isinstance(source, SourceInfoV1) and source.source_id == "library"
        params = {"filters": {"language": "en"}, "limit": 1}
        page = await tools.call("search_by_metadata", params)
        params["cursor"] = page.meta.next_cursor
        next_page = await tools.call("search_by_metadata", params)
        assert (
            isinstance(next_page, AgentSearchResultV1)
            and next_page.results[0].chunk_id == "c1"
        )
        for name in TOOLS:
            with pytest.raises(PermissionError):
                await KnowledgeTools(client, enabled=[]).call(name, {})
        rows[0]["source"]["revision"] = "2"
        if storage:
            with pytest.raises(ClientError):
                await client.request(
                    "PUT",
                    "v1/documents/guide/chunks",
                    json={"chunks": rows[:1]},
                    headers={"If-Match": "1"},
                )
        else:
            await client.request(
                "PUT",
                "v1/documents/guide/chunks",
                json={"chunks": rows[:1]},
                headers={"If-Match": "1"},
            )
            assert len(await app.state.engine.index.scan()) == 1
            with pytest.raises(ClientError):
                await tools.call("get_chunk", ref)


async def test_isolation(rows: list[dict[str, Any]]) -> None:
    """Prevent callers from accessing passages outside their authorized scope."""
    token = "x" * 32
    grants = {"limited": {"token": token, "sources": ["other"]}}
    app = create_app(
        lambda: RetrievalEngine.from_config(overrides={"api": {"grants": grants}})
    )
    async with (
        app.router.lifespan_context(app),
        AsyncRetrievalClient(
            token=token, transport=httpx.ASGITransport(app=app)
        ) as client,
    ):
        from retrieval_engine.adapters.sources.files import records

        await app.state.engine.ingestion.execute(
            list(records("examples/data/chunks.json"))
        )
        assert not (await client.retrieve("hours")).hits
        with pytest.raises(ClientError):
            await client.ingest(rows)
        with pytest.raises(ClientError):
            await KnowledgeTools(client).call(
                "get_chunk", dict(chunk_id="c0", source_id="library")
            )
        with pytest.raises(ClientError):
            await client.request("GET", "v1/admin/indexes/memory/stats")
