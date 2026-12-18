"""Bounded counters. Caller and document identifiers never become labels."""

import json
import logging
from collections import Counter, defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from time import perf_counter


class Metrics:
    """Track aggregate request and stage measurements for one engine."""

    def __init__(self) -> None:
        """Initialize count and duration accumulators."""
        self.counts: Counter[str] = Counter()
        self.seconds: defaultdict[str, float] = defaultdict(float)

    @contextmanager
    def stage(self, name: str) -> Iterator[None]:
        """Measure elapsed time and count exceptions without suppressing them."""
        started = perf_counter()
        try:
            yield
        except Exception:
            self.counts[name + "_errors"] += 1
            raise
        finally:
            self.counts[name] += 1
            self.seconds[name] += perf_counter() - started

    def request(self, request_id: str, status: int, elapsed: float) -> None:
        """Record the status family and log request duration in milliseconds."""
        self.counts[f"http_{status // 100}xx"] += 1
        self.seconds["http"] += elapsed
        logging.getLogger("uvicorn.error").info(
            json.dumps(
                dict(
                    event="http_request",
                    request_id=request_id,
                    status=status,
                    ms=round(elapsed * 1000, 2),
                )
            )
        )

    def snapshot(self) -> dict[str, dict[str, int] | dict[str, float]]:
        """Copy accumulated counters and durations for reporting."""
        return {"counts": dict(self.counts), "seconds": dict(self.seconds)}
