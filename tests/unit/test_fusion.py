"""Verify hybrid candidate, revision and weighting invariants."""

from dataclasses import replace
from types import SimpleNamespace

import pytest

from retrieval_engine import RetrievalQuery
from retrieval_engine.bootstrap.retrieval import build_retrieval
from retrieval_engine.config.loading import load_engine_settings
from retrieval_engine.domain.documents.chunk import Chunk
from retrieval_engine.domain.retrieval.result import Hit, RetrievalResult
from retrieval_engine.strategies.fusion.reciprocal_rank import ReciprocalRank
from retrieval_engine.strategies.retrieval.hybrid import fuse


def test_rank_weights_tie_and_duplicates() -> None:
    """Check tie breaking, weighting and duplicate suppression in fusion."""
    assert ReciprocalRank().rank([["b", "b"], ["a"]], 2) == [
        ("a", 1 / 61),
        ("b", 1 / 61),
    ]
    assert ReciprocalRank((3, 1)).rank([["b"], ["a"]], 1) == [("b", 3 / 61)]
    with pytest.raises(ValueError):
        ReciprocalRank((1,)).rank([[], []], 1)


def test_conflicting_versions() -> None:
    """Reject candidate lists that disagree on a passage revision."""
    c = Chunk("a", "d", "text", {"connector": "test"}, {})
    with pytest.raises(ValueError, match="inconsistent"):
        fuse(
            [
                RetrievalResult((Hit(row, 1),))
                for row in [c, replace(c, content="changed")]
            ],
            2,
        )


async def test_shared_forward_and_weight_mapping() -> None:
    """Verify one query encoding and stable representation weight ordering."""
    settings = load_engine_settings(
        "configurations/bge_triple.yaml",
        overrides={
            "search": {
                "fusion": "weighted_reciprocal_rank",
                "weights": {"sparse": 5, "dense": 1, "multivector": 1},
            }
        },
    )
    modes = ("dense", "multivector", "sparse")
    calls = []

    async def encode(texts: list[str], *, query: bool) -> list[dict[str, str]]:
        """Tag each mock representation with its mode to expose routing mistakes."""
        calls.append((texts, query))
        return [{m: m for m in modes}]

    async def search(mode: str, vector: str, q: RetrievalQuery) -> list[Hit]:
        """Record the candidate depth and return a distinct hit for each mode."""
        assert (
            mode == vector
            and q.top_k == 20
            and q.filters == {"language": "de"}
            and q.sources == ("a",)
        )
        return [Hit(Chunk(mode, "d", "text", {"connector": "a"}, {}), 1)]

    encoder = SimpleNamespace(
        specification=SimpleNamespace(representations=modes), encode=encode
    )
    retrieve = build_retrieval(settings.search, encoder, SimpleNamespace(search=search))
    result = await retrieve.execute(
        RetrievalQuery("test", 1, {"language": "de"}, ("a",))
    )
    assert calls == [(["test"], True)]
    assert [h.chunk.id for h in result.hits] == ["sparse"]


@pytest.mark.parametrize(
    "weights",
    [
        {},
        {"sparse": 1},
        {"sparse": 1, "dense": 0},
        {"sparse": 1, "dense": float("inf")},
    ],
)
def test_bad_weights(weights: dict[str, float]) -> None:
    """Reject invalid weight sets before executing hybrid search."""
    with pytest.raises(ValueError):
        load_engine_settings(
            "configurations/bge.yaml",
            overrides={
                "search": {"fusion": "weighted_reciprocal_rank", "weights": weights}
            },
        )
