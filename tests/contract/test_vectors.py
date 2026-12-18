"""Check storage parity for dense, sparse and token-level retrieval."""

from dataclasses import replace

import pytest

from retrieval_engine.adapters.indexes.memory import MemoryIndex
from retrieval_engine.adapters.indexes.qdrant.client import QdrantIndex
from retrieval_engine.config.indexes.qdrant import Qdrant
from retrieval_engine.domain.documents.chunk import Chunk
from retrieval_engine.domain.embeddings.specification import EmbeddingSpec, Vector
from retrieval_engine.domain.retrieval.query import RetrievalQuery


@pytest.mark.parametrize("store", ["memory", "qdrant"])
async def test_representations(store: str) -> None:
    """Compare representation scores against the expected vector operations."""
    modes: dict[str, Vector] = {
        "dense": [1.0, 0.0],
        "sparse": {3: 1.0},
        "multivector": [[1.0, 0.0], [0.0, 1.0]],
    }
    spec = EmbeddingSpec("fixture", "1", 2, tuple(modes), 8, "local", "float32")
    idx = (
        MemoryIndex()
        if store == "memory"
        else await QdrantIndex.open(Qdrant(provider="qdrant", host=":memory:"), spec)
    )
    c = Chunk("abc", "d", "hi", {"connector": "x"}, {})
    await idx.write([(c, modes)], set())
    for mode, v in modes.items():
        hits = await idx.search(mode, v, RetrievalQuery("test"))
        assert hits[0].chunk == c
        assert hits[0].score == pytest.approx(2 if mode == "multivector" else 1)
    new = replace(c, id="second")
    await idx.rebuild([(new, modes)])
    assert await idx.scan() == [new]
    assert await idx.rollback() == 1
    assert await idx.scan() == [c]
    await idx.write([], {c.key})
    assert not await idx.scan()
    await idx.close()
