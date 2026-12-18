"""Measure synthetic questions with an ephemeral in-memory index."""

import argparse
import asyncio
import json
import sys
from pathlib import Path
from time import perf_counter
from typing import Any

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.mappers.canonical import to_chunk
from retrieval_engine.adapters.sources.files import records
from retrieval_engine.domain.documents.chunk import Chunk, digest

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evaluation.metrics import metrics
from evaluation.reporting import BenchmarkReport, report


def corpus(dataset: str | None) -> tuple[list[Chunk], list[dict[str, Any]]]:
    """Load passages and questions for the selected synthetic benchmark."""
    if dataset == "northstar_advanced":
        from examples.datasets.northstar_advanced.generate import generate

        return generate()
    if not dataset:
        return list(records("examples/data/chunks.json")), json.loads(
            Path(__file__).with_name("queries.json").read_text()
        )
    from evaluation.datasets import read_dataset, resolve

    _, rows, questions, truth = read_dataset(resolve(dataset))
    return list(map(to_chunk, rows)), [
        dict(
            query_id=q.query_id,
            category=q.category,
            language=q.language,
            text=q.query,
            filters=q.filters,
            relevant=truth[q.query_id],
        )
        for q in questions
    ]


async def run(
    profile: str | Path,
    k: int = 2,
    dataset: str | None = None,
    strategy: str | None = None,
) -> BenchmarkReport:
    """Measure indexing, query latency and quality in a disposable memory index."""
    data, queries = corpus(dataset)
    options: dict[str, object] = {"index": {"provider": "memory"}}
    if strategy:
        options["search"] = {"strategy": strategy}
        if strategy != "hybrid":
            options["embedding"] = {
                "representations": [
                    "multivector" if strategy == "colbert" else strategy
                ]
            }
    async with RetrievalEngine.from_config(profile, overrides=options) as engine:
        start = perf_counter()
        await engine.ingestion.execute(data)
        throughput = len(data) / (perf_counter() - start)
        timings = []
        scores = []
        empty = []
        for row in queries:
            start = perf_counter()
            hits = (
                await engine.retrieve(
                    RetrievalQuery(row["text"], k, row.get("filters", {}))
                )
            ).hits
            timings.append((perf_counter() - start) * 1000)
            if row["relevant"]:
                scores.append(metrics([h.chunk.id for h in hits], row["relevant"], k))
            else:
                empty.append(int(not hits))
        return report(
            profile,
            engine.encoder.specification,
            digest([queries, [c.citation for c in data]]),
            k,
            timings,
            scores,
            empty,
            throughput,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", nargs="?", default="configurations/local.yaml")
    parser.add_argument("--dataset")
    parser.add_argument("--k", type=int, default=2)
    parser.add_argument("--strategy", choices=["dense", "sparse", "colbert", "hybrid"])
    args = parser.parse_args()
    print(
        json.dumps(
            asyncio.run(run(args.profile, args.k, args.dataset, args.strategy)),
            indent=2,
        )
    )
