"""Exercise mutation recovery and input quarantine behavior."""

from pathlib import Path
from typing import Any

import pytest
from retrieval_contracts.v1 import ChunkV1

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.mappers.canonical import to_chunk
from retrieval_engine.adapters.sources.files import records


async def test_rollback(rows: list[dict[str, Any]]) -> None:
    """Check that failed ingestion preserves previously stored records."""
    async with RetrievalEngine.from_config() as e:
        chunk = to_chunk(ChunkV1(**rows[0]))
        await e.ingestion.execute([chunk])
        rows[0]["source"]["revision"] = "2"
        rows[0]["page_content"] = "x " * 1024
        with pytest.raises(ValueError):
            await e.ingestion.execute(
                [to_chunk(ChunkV1(**rows[0]))], replace=True, expected="1"
            )
        assert await e.index.scan() == [chunk]
        rows[0]["page_content"] = "moon"
        replacement = to_chunk(ChunkV1(**rows[0]))
        await e.ingestion.execute([replacement], replace=True, expected="1")
        await e.ingestion.execute([replacement], replace=True, expected="1")
        with pytest.raises(ValueError):
            await e.ingestion.execute([chunk], replace=True, expected="1")
        assert (await e.retrieve(RetrievalQuery("moon"))).hits[0].chunk == replacement


def test_sources(tmp_path: Path) -> None:
    """Exercise supported source formats and malformed record handling."""
    assert list(records("examples/data/chunks.json")) == list(
        records("examples/data/chunks.jsonl")
    )
    assert len(list(records("examples/data/documents.json", "documents"))) == 2
    bad = tmp_path / "bad.jsonl"
    bad.write_text("broken\n{}")
    errors: list[dict[str, str | int]] = []
    assert not list(records(bad, errors=errors))
    assert [r["record"] for r in errors] == [1, 2]
