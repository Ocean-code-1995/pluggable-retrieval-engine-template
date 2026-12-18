"""Verify engine lifecycle and mutation guarantees across index providers."""

import asyncio
from dataclasses import replace

import pytest
from pytest import MonkeyPatch

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.sources.files import records
from retrieval_engine.config.loading import load_engine_settings


@pytest.mark.parametrize("storage", [{}, {"provider": "qdrant", "host": ":memory:"}])
async def test_lifecycle(storage: dict[str, str]) -> None:
    """Exercise replay, source isolation, filtering and deletion on each backend."""
    async with RetrievalEngine.from_config(overrides={"index": storage}) as engine:
        c = next(records("examples/data/chunks.json"))
        q = RetrievalQuery("library", filters={"language": "en"}, sources=("library",))
        assert not (await engine.retrieve(q)).hits
        assert (await engine.ingestion.execute([c])).acknowledged == 1
        assert (await engine.ingestion.execute([c])).unchanged == 1
        (hit,) = (await engine.retrieve(q)).hits
        assert hit.chunk == c
        assert not (await engine.retrieve(replace(q, sources=("other",)))).hits
        assert not (await engine.retrieve(replace(q, filters={"language": "de"}))).hits
        assert await engine.ingestion.delete(c.namespace, c.id) == 1
        assert not (await engine.retrieve(q)).hits


async def test_racing_replacements() -> None:
    """Ensure competing updates cannot both replace the same revision."""
    async with RetrievalEngine.from_config() as e:
        rows = list(records("examples/data/chunks.json"))
        await e.ingestion.execute(rows)

        async def change(rev: str) -> None:
            """Attempt one revision change using the shared prior version."""
            c = replace(rows[0], source=rows[0].source | {"revision": rev})
            await e.ingestion.execute([c], replace=True, expected="1")

        results = await asyncio.gather(change("2"), change("3"), return_exceptions=True)
        assert sorted(map(str, results)) == ["None", "stale_revision"]
        assert len(await e.index.scan()) == 1


def test_profiles(monkeypatch: MonkeyPatch) -> None:
    """Check profile selection and configuration overrides."""
    monkeypatch.setenv("RETRIEVAL__EMBEDDING__BATCH_SIZE", "7")
    embedding = load_engine_settings("configurations/bge.yaml").embedding
    assert embedding.runtime == "embedded" and embedding.batch_size == 7
    assert (
        load_engine_settings("configurations/remote.yaml").embedding.runtime == "remote"
    )
    with pytest.raises(ValueError):
        load_engine_settings("configurations/vago.yaml")
    with pytest.raises(ValueError):
        load_engine_settings("configurations/hosted.yaml")
    monkeypatch.setenv("RETRIEVAL__EMBEDDING__API_KEY", "temporary")
    assert (
        load_engine_settings("configurations/hosted.yaml").embedding.runtime == "hosted"
    )
    settings = load_engine_settings(
        "configurations/hosted.yaml", overrides={"embedding": {"runtime": "embedded"}}
    )
    assert not hasattr(settings.embedding, "api_key")


@pytest.mark.parametrize("splitter,count", [("whole", 1), ("paragraphs", 2)])
async def test_documents(splitter: str, count: int) -> None:
    """Verify the configured splitter produces the expected passage count."""
    import json
    from pathlib import Path

    import httpx

    from retrieval_engine.api.app import create_app
    from retrieval_engine.sdk import AsyncRetrievalClient

    app = create_app(
        lambda: RetrievalEngine.from_config(
            overrides={"ingestion": {"splitter": splitter}}
        )
    )
    path = Path("examples/data/documents.json")
    async with (
        app.router.lifespan_context(app),
        AsyncRetrievalClient(transport=httpx.ASGITransport(app=app)) as client,
    ):
        e = app.state.engine
        rows = list(records(path, "documents", splitter=e.splitter))
        assert len(rows) == count
        response = await client.request(
            "POST",
            "v1/documents",
            json={"documents": json.loads(await asyncio.to_thread(path.read_text))},
        )
        assert response["ids"] == [c.id for c in rows]
        assert (await e.ingestion.execute(rows)).unchanged == count
        assert (await e.index.scan()) == rows
