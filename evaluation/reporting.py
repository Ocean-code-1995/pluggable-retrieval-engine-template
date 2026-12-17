import math
import platform
from dataclasses import asdict
from statistics import mean


def report(profile, spec, dataset, k, timings, scores, empty, throughput):
    times = sorted(timings)
    return dict(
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
