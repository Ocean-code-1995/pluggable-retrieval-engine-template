"""Protect optional scores and external payload shapes at typed boundaries."""

import httpx
import pytest

from retrieval_engine.adapters.indexes.qdrant.client import passage, payload_vector
from retrieval_engine.application.retrieval.retrieve import Retrieve
from retrieval_engine.domain.documents.chunk import Chunk
from retrieval_engine.domain.retrieval.query import RetrievalQuery
from retrieval_engine.domain.retrieval.result import Hit, RetrievalResult
from retrieval_engine.sdk.transport import decode


async def test_score_floor_requires_a_score() -> None:
    """Retain unscored evidence only when no minimum score is configured."""
    chunk = Chunk("p", "d", "Example", {"connector": "demo"}, {})
    unscored = Hit(chunk)
    at_limit = Hit(chunk, 0.5)

    class Candidates:
        """Simulate a strategy returning evidence with mixed scoring coverage."""

        async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
            """Supply one unscored hit and one at the inclusive threshold."""
            return RetrievalResult((unscored, at_limit))

    query = RetrievalQuery("example")
    strategy = Candidates()
    assert (await Retrieve(strategy, 5, (), None).execute(query)).hits == (
        unscored,
        at_limit,
    )
    assert (await Retrieve(strategy, 5, (), 0.5).execute(query)).hits == (at_limit,)


def test_incomplete_index_payloads() -> None:
    """Reject missing passage data and dense values presented as sparse weights."""
    with pytest.raises(ValueError, match="missing_payload"):
        passage(None)
    with pytest.raises(ValueError, match="invalid_sparse_vector"):
        payload_vector("sparse", [1.0])


def test_sdk_envelope() -> None:
    """Reject a successful response whose JSON is not an API object."""
    with pytest.raises(ValueError, match="invalid_response"):
        decode(httpx.Response(200, json=[]))
