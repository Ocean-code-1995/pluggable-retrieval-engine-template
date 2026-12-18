"""Validate saved rankings before combining independent worker outputs."""

from collections.abc import Mapping, Sequence

from evaluation.experiments.specification import Suite
from retrieval_engine.domain.documents.chunk import Chunk


def check_rankings(
    rankings: Mapping[str, list[list[str]]],
    queries: Sequence[object],
    suite: Suite,
    by_key: Mapping[str, Chunk],
) -> None:
    """Reject missing signals, duplicate keys and rankings outside the corpus."""
    expected = {s for exp in suite.experiments for s in exp.sources}
    if not expected.issubset(rankings):
        raise ValueError("Missing signal")
    for lists in rankings.values():
        if len(lists) != len(queries) or any(
            len(keys) > suite.depth
            or len(set(keys)) != len(keys)
            or not set(keys) <= by_key.keys()
            for keys in lists
        ):
            raise ValueError("Invalid cached rankings")


def check_worker(result: Mapping[str, object], fingerprint: str, depth: int) -> None:
    """Require cached results to match the corpus fingerprint and ranking depth."""
    if result["dataset"] != fingerprint:
        raise ValueError("Mismatched corpus or query revisions")
    if result["depth"] != depth:
        raise ValueError("Mismatched candidate depth")
