"""One model, one interpreter, one encoding per input across all experiments."""

import asyncio
import json
import platform
import resource
import sys
from dataclasses import asdict
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from evaluation.benchmark import corpus
from retrieval_engine import RetrievalEngine
from retrieval_engine.domain.documents.chunk import digest

from .exact import Exact, Packed


async def run(profile: str, dataset: str, depth: int, output: str | Path) -> None:
    """Measure a single model in isolation and save replayable ranked keys."""
    data, queries = corpus(dataset)
    options: dict[str, object] = {"index": {"provider": "memory"}}
    if profile == "bge":
        options["embedding"] = {"representations": ["dense", "sparse", "multivector"]}
    elif profile != "vago":
        raise ValueError(profile)
    start = perf_counter()
    engine = RetrievalEngine.from_config(
        f"configurations/{profile}.yaml", overrides=options
    )
    expected = {
        "bge": "BAAI/bge-m3",
        "vago": "VAGOsolutions/SauerkrautLM-MoEdernColBERT-115M",
    }
    if (
        engine.settings.embedding.runtime != "embedded"
        or engine.settings.embedding.model != expected[profile]
    ):
        raise ValueError("Unexpected benchmark model override")
    async with engine:
        load = perf_counter() - start
        encoder = engine.encoder
        start = perf_counter()
        rows: list[dict[str, Packed]] = []
        for i in range(0, len(data), 16):
            vectors = await encoder.encode(
                [c.content for c in data[i : i + 16]], query=False
            )
            rows.extend(
                {
                    k: v if k == "sparse" else np.asarray(v, dtype=np.float32)
                    for k, v in row.items()
                }
                for row in vectors
            )
        indexes = {
            mode: Exact(data, rows, mode)
            for mode in encoder.specification.representations
        }
        del rows, vectors
        elapsed = perf_counter() - start
        timings = []
        rankings: dict[str, list[list[str]]] = {mode: [] for mode in indexes}
        cpu = process_time()
        for q in queries:
            t = perf_counter()
            (query,) = await encoder.encode([q["text"]], query=True)
            for mode, index in indexes.items():
                rankings[mode].append(index.rank(query[mode], q["filters"], int(depth)))
            timings.append(1000 * (perf_counter() - t))
        usage = 100000 * (process_time() - cpu) / sum(timings)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
        result = dict(
            dataset=digest([queries, [c.citation for c in data]]),
            platform=platform.platform(),
            depth=int(depth),
            spec=asdict(encoder.specification),
            device=engine.settings.embedding.device,
            load_seconds=load,
            index_seconds=elapsed,
            docs_per_second=len(data) / elapsed,
            query_cpu_percent=usage,
            peak_bytes=peak,
            bytes_per_chunk={k: v.size / len(data) for k, v in indexes.items()},
            timings_ms=timings,
            rankings=rankings,
        )
        await asyncio.to_thread(Path(output).write_text, json.dumps(result))


if __name__ == "__main__":
    profile, dataset, depth, output = sys.argv[1:]
    asyncio.run(run(profile, dataset, int(depth), output))
