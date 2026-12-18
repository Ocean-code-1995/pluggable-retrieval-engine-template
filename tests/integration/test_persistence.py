"""Protect stored embeddings against incompatible model changes."""

from pathlib import Path

import pytest

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.sources.files import records


async def test_restart_and_fingerprint(tmp_path: Path) -> None:
    """Verify persistence across reopening and reject incompatible fingerprints."""

    def open_index(size: int = 384) -> RetrievalEngine:
        """Configure the same storage directory with a chosen vector dimension."""
        return RetrievalEngine.from_config(
            "configurations/disk.yaml",
            overrides={
                "index": {"path": str(tmp_path)},
                "embedding": {"dimension": size},
            },
        )

    async with open_index() as engine:
        await engine.ingestion.execute(list(records("examples/data/chunks.json")))
    with pytest.raises(ValueError, match="index_mismatch"):
        async with open_index(512):
            pytest.fail("incompatible collection")
    async with open_index() as engine:
        assert (await engine.retrieve(RetrievalQuery("library hours"))).hits[
            0
        ].chunk.id == "c0"
