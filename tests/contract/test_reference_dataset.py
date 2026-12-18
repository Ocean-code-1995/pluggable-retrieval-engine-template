"""Protect consistency between prepared documents and relevance judgments."""

import json
from pathlib import Path
from shutil import copytree

import pytest
from retrieval_contracts.v1 import AgentSearchResultV1, RetrievalResultV1

from evaluation.datasets import read_dataset, resolve


def test_reference() -> None:
    """Validate the checked-in reference corpus and judgments together."""
    root = resolve("northstar")
    docs, chunks, queries, judgments = read_dataset(root)
    assert (len(docs), len(chunks), len(queries)) == (5, 81, 40)
    assert sum(not v for v in judgments.values()) == 3
    result = RetrievalResultV1.model_validate_json(
        (root / "expected/retrieval_results.json").read_bytes()
    )
    agent = AgentSearchResultV1.model_validate_json(
        (root / "expected/agent_evidence.json").read_bytes()
    )
    assert result.hits[0].citation_id == agent.results[0].citation_id
    assert result.hits[0].chunk_id == judgments["q001"][0]


def test_reject_dangling_judgment(tmp_path: Path) -> None:
    """Reject relevance judgments pointing to absent passages."""
    root = copytree(resolve("northstar"), tmp_path / "northstar")
    path = root / "evaluation/relevance.json"
    values = json.loads(path.read_text())
    values["q001"] = ["missing"]
    path.write_text(json.dumps(values))
    with pytest.raises(ValueError, match="q001"):
        read_dataset(root)
