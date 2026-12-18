"""Evaluate candidate replay by signal, language and question category."""

from collections.abc import Mapping, Sequence
from math import ceil
from statistics import mean
from time import perf_counter
from typing import Any

from evaluation.experiments.specification import Experiment
from evaluation.metrics import metrics
from retrieval_engine.domain.documents.chunk import Chunk
from retrieval_engine.strategies.fusion.reciprocal_rank import ReciprocalRank


def timing(samples: Sequence[float]) -> dict[str, float | None]:
    """Report nearest-rank latency percentiles and mean-based throughput."""
    return {
        f"p{p}_ms": sorted(samples)[ceil(len(samples) * p / 100) - 1]
        for p in (50, 95, 99)
    } | {"queries_per_second": 1000 / mean(samples) if any(samples) else None}


def compare(
    experiment: Experiment,
    constant: int,
    queries: list[dict[str, Any]],
    rankings: Mapping[str, list[list[str]]],
    by_key: Mapping[str, Chunk],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Replay stored candidate lists and separate quality from unsupported queries."""
    policy = ReciprocalRank(experiment.weights, constant)
    details = []
    times = []
    for i, q in enumerate(queries):
        lists = [rankings[source][i] for source in experiment.sources]
        start = perf_counter()
        keys = (
            lists[0][:10] if len(lists) == 1 else [k for k, _ in policy.rank(lists, 10)]
        )
        if len(lists) > 1:
            times.append((perf_counter() - start) * 1000)
        chunks = [by_key[k] for k in keys]
        ids = [c.id for c in chunks]
        truth = q["relevant"]
        scores = (
            {
                f"{m}@{k}": v
                for k in (1, 3, 5, 10)
                for m, v in metrics(ids, truth, k).items()
            }
            if truth
            else {}
        )
        details.append(
            dict(
                **q, returned=ids, missing=sorted(set(truth) - set(ids)), scores=scores
            )
        )

    def average(rows: list[dict[str, Any]]) -> dict[str, float]:
        """Average per-question quality measures within an answerable group."""
        return (
            {key: mean(row["scores"][key] for row in rows) for key in rows[0]["scores"]}
            if rows
            else {}
        )

    valid = [r for r in details if r["scores"]]
    negatives = [r for r in details if not r["scores"]]
    fp = sum(bool(r["returned"]) for r in negatives)
    groups = {
        f"{attr}={value}": average([r for r in valid if r[attr] == value])
        for attr in ("language", "category")
        for value in sorted({r[attr] for r in valid})
    }
    result = dict(
        name=experiment.name,
        sources=" + ".join(experiment.sources),
        **average(valid),
        false_positives=fp,
        unsupported=len(negatives),
        no_answer_accuracy=1 - fp / len(negatives) if negatives else None,
    )
    return result, dict(
        groups=groups, replay=timing(times) if times else None, questions=details
    )
