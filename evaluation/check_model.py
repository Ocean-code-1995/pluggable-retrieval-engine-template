"""Check a pinned model against native local Qdrant and a Python reference."""

import asyncio
import math
import sys
from pathlib import Path

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.sources.files import records
from retrieval_engine.domain.retrieval.scoring import similarity


async def check(profile: str | Path) -> None:
    """Check the configured model against synthetic query and document inputs."""
    rows = list(records("examples/data/chunks.json"))
    query = RetrievalQuery("library hours", 3)
    async with RetrievalEngine.from_config(
        profile, overrides={"index": {"provider": "qdrant", "host": ":memory:"}}
    ) as engine:
        docs = await engine.ingestion.indexing.prepare(rows)
        await engine.index.write(docs, set())
        (vectors,) = await engine.encoder.encode([query.text], query=True)
        for mode, vector in vectors.items():
            reference = {c.id: similarity(mode, vector, v[mode]) for c, v in docs}
            native = await engine.index.search(mode, vector, query)
            for hit in native:
                assert hit.score is not None
                assert math.isclose(
                    hit.score, reference[hit.chunk.id], rel_tol=1e-4, abs_tol=1e-5
                )
            assert all(
                value <= 1e-5 or any(h.chunk.id == key for h in native)
                for key, value in reference.items()
            )
            print(mode, reference)
        hits = (await engine.retrieve(query)).hits
        assert hits[0].chunk.id == "c0"
        print("Top hit", hits[0].chunk.id)


if __name__ == "__main__":
    asyncio.run(check(sys.argv[1]))
