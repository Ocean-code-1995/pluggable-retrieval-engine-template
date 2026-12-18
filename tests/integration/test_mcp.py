"""Test MCP discovery and delegation with real client transports."""

import asyncio
import secrets
import socket
import sys
import time
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from typing import Any

import httpx
import jwt
import uvicorn
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client
from starlette.applications import Starlette

from retrieval_engine import RetrievalEngine
from retrieval_engine.adapters.integrations.mcp.server import create_server
from retrieval_engine.api.app import create_app
from retrieval_engine.config.loading import load_mcp_settings
from retrieval_engine.tools.definitions import TOOLS


@asynccontextmanager
async def listen(factory: Callable[[str], Starlette]) -> AsyncIterator[str]:
    """Yield a temporary loopback endpoint and stop the server on exit."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        url = "http://127.0.0.1:" + str(sock.getsockname()[1])
        server = uvicorn.Server(
            uvicorn.Config(factory(url), log_level="error", access_log=False)
        )
        task = asyncio.create_task(server.serve(sockets=[sock]))
        try:
            async with asyncio.timeout(10):
                while not server.started:
                    if task.done():
                        await task
                    await asyncio.sleep(0.02)
            yield url
        finally:
            server.should_exit = True
            await task


async def test_real_clients(rows: list[dict[str, Any]]) -> None:
    """Verify tool access over stdio and independent authenticated HTTP sessions."""
    tokens = {n: secrets.token_urlsafe(32) for n in ("alpha", "beta")}
    grants = {
        n: dict(
            token=t,
            sources=["library"] if n == "alpha" else ["other"],
            scopes=["search", "chunks", "sources", "documents", "write"],
        )
        for n, t in tokens.items()
    }
    app = create_app(
        lambda: RetrievalEngine.from_config(overrides={"api": {"grants": grants}})
    )
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public = (
        key.public_key()
        .public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        )
        .decode()
    )
    issuer = "https://auth.example/"

    async def verify_tools(session: ClientSession) -> None:
        """Exercise advertised tools and validate their structured responses."""
        catalog = (await session.list_tools()).tools
        assert {t.name: (t.inputSchema, t.outputSchema) for t in catalog} == {
            name: (tool.input.model_json_schema(), tool.output.model_json_schema())
            for name, tool in TOOLS.items()
        }
        doc = {"source_id": "library", "document_id": "guide"}
        ref = {"source_id": "library", "chunk_id": "c0"}
        for name, args in {
            "get_document_metadata": doc,
            "get_document_sections": doc,
            "get_neighboring_chunks": ref,
            "get_chunk": ref,
            "list_knowledge_sources": {},
            "search_by_metadata": {"filters": {"language": "en"}},
            "search_knowledge": {"query": "hours"},
        }.items():
            assert isinstance(args, dict)
            response = await session.call_tool(name, args)
            assert not response.isError, name
            assert TOOLS[name].output.model_validate(response.structuredContent).results

    async with listen(lambda _: app) as upstream:
        async with httpx.AsyncClient() as client:
            (
                await client.post(
                    upstream + "/v1/chunks",
                    json={"chunks": rows},
                    headers={"Authorization": "Bearer " + tokens["alpha"]},
                )
            ).raise_for_status()

        def make(url: str) -> Starlette:
            """Create an HTTP gateway with an audience matching the temporary endpoint."""
            settings = load_mcp_settings(
                overrides=dict(
                    upstream={"base_url": upstream},
                    authentication=dict(
                        issuer=issuer,
                        audience=url + "/mcp",
                        public_key=public,
                        upstream_tokens=tokens,
                    ),
                )
            )
            return create_server(settings).streamable_http_app()

        async with listen(make) as url:

            async def probe(name: str) -> None:
                """Verify that the named caller can only discover and read authorized data."""
                scope = "retrieval:access retrieval:search"
                if name == "alpha":
                    scope += " retrieval:documents retrieval:chunks retrieval:sources"
                token = jwt.encode(
                    dict(
                        sub=name,
                        client_id=name,
                        iss=issuer,
                        aud=url + "/mcp",
                        scope=scope,
                        exp=int(time.time()) + 60,
                    ),
                    key,
                    algorithm="RS256",
                )
                async with (
                    httpx.AsyncClient(
                        headers={"Authorization": "Bearer " + token}
                    ) as http,
                    streamable_http_client(url + "/mcp", http_client=http) as (
                        read,
                        write,
                        _,
                    ),
                    ClientSession(read, write) as session,
                ):
                    await session.initialize()
                    names = {t.name for t in (await session.list_tools()).tools}
                    assert names == (
                        set(TOOLS)
                        if name == "alpha"
                        else {"search_knowledge", "search_by_metadata"}
                    )
                    if name == "alpha":
                        await verify_tools(session)
                    search = await session.call_tool(
                        "search_knowledge", {"query": "hours"}
                    )
                    assert not search.isError
                    assert search.structuredContent is not None
                    assert bool(search.structuredContent["results"]) == (
                        name == "alpha"
                    )
                    direct = await session.call_tool(
                        "get_chunk", {"source_id": "library", "chunk_id": "c0"}
                    )
                    assert direct.isError == (name == "beta")

            await asyncio.gather(probe("alpha"), probe("beta"))
        params = StdioServerParameters(
            command=sys.executable,
            args=[
                "-m",
                "retrieval_engine.cli.main",
                "--profile",
                "configurations/stdio.yaml",
                "mcp",
            ],
            env={
                "MCP__AUTHENTICATION__TOKEN": tokens["alpha"],
                "MCP__UPSTREAM__BASE_URL": upstream,
            },
        )
        async with stdio_client(params) as (r, w), ClientSession(r, w) as session:
            await session.initialize()
            await verify_tools(session)
            assert not (
                await session.call_tool("search_knowledge", {"query": "hours"})
            ).isError


async def test_reference_evidence() -> None:
    """Compare live MCP evidence with the reference dataset snapshot."""
    import json

    from evaluation.datasets import read_dataset
    from examples.datasets.schema import resolve
    from retrieval_engine.sdk import AsyncRetrievalClient

    root = resolve("northstar")
    _, chunks, queries, _ = read_dataset(root)
    expected = json.loads(
        await asyncio.to_thread((root / "expected/agent_evidence.json").read_text)
    )
    token = secrets.token_urlsafe(32)
    grants = {
        "example": {
            "token": token,
            "sources": ["northstar"],
            "scopes": ["search", "chunks", "write"],
        }
    }
    app = create_app(
        lambda: RetrievalEngine.from_config(
            "configurations/local.yaml", overrides={"api": {"grants": grants}}
        )
    )
    async with listen(lambda _: app) as url:
        async with AsyncRetrievalClient(url, token=token) as client:
            await client.ingest(chunks)
        params = StdioServerParameters(
            command=sys.executable,
            args=[
                "-m",
                "retrieval_engine.cli.main",
                "--profile",
                "configurations/stdio.yaml",
                "mcp",
            ],
            env={"MCP__AUTHENTICATION__TOKEN": token, "MCP__UPSTREAM__BASE_URL": url},
        )
        async with (
            stdio_client(params) as (read, write),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            response = await session.call_tool(
                "search_knowledge", {"query": queries[0].query, "top_k": 1}
            )
            assert not response.isError
            result = response.structuredContent
            assert result is not None
            result["meta"]["request_id"] = "example-tool-call"
            assert result == expected
