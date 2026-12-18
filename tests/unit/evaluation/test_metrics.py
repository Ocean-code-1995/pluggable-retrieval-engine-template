"""Pin the definitions of ranking quality and timing statistics."""

import pytest

from evaluation.metrics import metrics
from evaluation.reporting import report
from retrieval_engine.domain.embeddings.specification import EmbeddingSpec


def test_cutoff_and_discount() -> None:
    """Validate cutoff denominators and logarithmic rank discounting."""
    scores = metrics(["a", "b", "c"], ["b", "c"], 2)
    assert scores["recall"] == scores["precision"] == scores["mrr"] == 0.5
    assert scores["ndcg"] == pytest.approx(0.3868528072)
    with pytest.raises(ValueError):
        metrics(["a"], [], 1)


def test_percentile() -> None:
    """Check nearest-rank percentiles on a known latency distribution."""
    spec = EmbeddingSpec("demo", "1", 2, ("dense",), 5, "word", "float32")
    data = report("test", spec, "id", 2, list(range(1, 41)), [], [1, 0], 10)
    assert data["p95_ms"] == 38
    assert data["no_answer_accuracy"] == 0.5
