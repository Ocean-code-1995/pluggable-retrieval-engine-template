"""Build a comparable machine-readable summary for each offline benchmark."""

import math
import platform
from dataclasses import asdict
from pathlib import Path
from statistics import mean
from typing import TypedDict

from retrieval_engine.domain.embeddings.specification import (
    CompositeSpec,
    EmbeddingSpec,
)


class BenchmarkReport(TypedDict):
    """Keep quality and latency results tied to their dataset and encoder."""

    profile: str
    platform: str
    spec: dict[str, object]
    dataset: str | None
    k: int
    queries: int
    quality: dict[str, float]
    no_answer_accuracy: float | None
    chunks_per_second: float
    p50_ms: float
    p95_ms: float


def report(
    profile: str | Path,
    spec: EmbeddingSpec | CompositeSpec,
    dataset: str | None,
    k: int,
    timings: list[float],
    scores: list[dict[str, float]],
    empty: list[int],
    throughput: float,
) -> BenchmarkReport:
    """Summarize quality, latency and throughput alongside model provenance."""
    times = sorted(timings)
    return BenchmarkReport(
        profile=str(profile),
        platform=platform.platform(),
        spec=asdict(spec),
        dataset=dataset,
        k=k,
        queries=len(times),
        quality={key: mean(r[key] for r in scores) for key in scores[0]}
        if scores
        else {},
        no_answer_accuracy=mean(empty) if empty else None,
        chunks_per_second=throughput,
        p50_ms=times[math.ceil(0.5 * len(times)) - 1],
        p95_ms=times[math.ceil(0.95 * len(times)) - 1],
    )
