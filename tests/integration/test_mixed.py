"""Exercise isolated model workers and partition consistency checks."""

from dataclasses import replace

import pytest
from pytest import MonkeyPatch

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.indexes.partitioned import PartitionedIndex
from retrieval_engine.adapters.indexes.qdrant.client import QdrantIndex
from retrieval_engine.bootstrap.composite import ModelProcess
from retrieval_engine.config.embeddings.embedded import Embedded
from retrieval_engine.domain.documents.chunk import Chunk
from retrieval_engine.domain.embeddings.specification import Vector


async def test_model_process() -> None:
    """Exercise inference in a separate worker process."""
    worker = ModelProcess(Embedded(dimension=8))
    try:
        docs = await worker.encode(["dog"] * 6, False)
        assert len(docs) == 6 and docs[:1] == await worker.encode(["dog"], True)
    finally:
        await worker.close()


@pytest.mark.parametrize("layout", ["separate", "shared"])
async def test_mixed_qdrant(layout: str, monkeypatch: MonkeyPatch) -> None:
    """Compare mixed representations across shared and partitioned Qdrant layouts."""

    async def stub(
        self: ModelProcess, texts: list[str], query: bool
    ) -> list[dict[str, Vector]]:
        """Supply deterministic representations without loading model weights."""
        d = self.settings.dimension
        v = [1.0] + [0.0] * (d - 1)
        return [
            {"dense": v, "sparse": {3: 1.0}} if d == 1024 else {"multivector": [v]}
            for _ in texts
        ]

    monkeypatch.setattr(ModelProcess, "encode", stub)
    opts = {
        "embedding": {"trust_remote_code": True, "layout": layout},
        "index": {"host": ":memory:"},
    }
    async with RetrievalEngine.from_config(
        "configurations/mixed.yaml", overrides=opts
    ) as engine:
        c = Chunk("c", "d", "text", {"connector": "test", "revision": "1"}, {})
        await engine.ingestion.execute([c])
        assert (await engine.ingestion.execute([c])).unchanged == 1
        hits = (await engine.retrieve(RetrievalQuery("hello"))).hits
        assert hits[0].score == pytest.approx(3 / 61)
        if layout == "separate":
            assert isinstance(engine.index, PartitionedIndex)
            part = engine.index.routes["multivector"]
            await part.write(
                [
                    (
                        replace(c, content="different"),
                        {"multivector": [[1.0] + [0.0] * 127]},
                    )
                ],
                set(),
            )
            with pytest.raises(ValueError, match="inconsistent"):
                await engine.retrieve(RetrievalQuery("hello"))
        else:
            assert isinstance(engine.index, QdrantIndex)
            assert engine.index.settings["vectors_config"]["multivector"].size == 128
            assert engine.index.settings["vectors_config"]["dense"].size == 1024
