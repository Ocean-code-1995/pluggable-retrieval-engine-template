"""Run the handbook as executable documentation, without loading model weights."""

import re
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

import numpy as np
import pytest
import yaml

from evaluation.experiments.bm25 import baseline
from evaluation.metrics import metrics
from examples.datasets.northstar_advanced.generate import generate
from retrieval_engine.bootstrap.embeddings import unit
from retrieval_engine.config.loading import load_engine_settings
from retrieval_engine.domain.retrieval.scoring import similarity
from retrieval_engine.strategies.fusion.reciprocal_rank import ReciprocalRank
from scripts.theory.generate import figures

ROOT = Path("docs/theory")


def block(path: Path, language: str) -> list[str]:
    """Read fenced examples for one language from a handbook chapter."""
    return re.findall(r"```" + language + r"\n(.*?)\n```", path.read_text(), re.S)


@pytest.fixture(scope="module")
def examples() -> dict[str, dict[str, Any]]:
    """Execute published Python examples and retain each chapter's namespace."""
    results = {}
    for path in ROOT.rglob("*.md"):
        for code in block(path, "python"):
            namespace: dict[str, Any] = {}
            exec(compile(code, str(path), "exec"), namespace)
            results[path.stem] = namespace
    return results


def table(chapter: str) -> list[list[str]]:
    """Extract candidate rows from a published scoring table."""
    return [
        [v.strip() for v in line.strip("|").split("|")]
        for line in (ROOT / (chapter + ".md")).read_text().splitlines()
        if re.match(r"^\| [ABC] \|", line)
    ]


def test_shapes_and_pooling(examples: dict[str, dict[str, Any]]) -> None:
    """Verify published calculations against the underlying vector operations."""
    sim = examples["similarity-metrics"]
    assert sim["cosine"] == pytest.approx(0.96)
    assert sim["distance_squared"] == pytest.approx(0.08)
    assert examples["bge-m3"]["dense"] == pytest.approx(unit([4, 3], 2))
    assert examples["transformer-embeddings"]["output"][0] == pytest.approx(
        [0.670, 0.330], abs=0.0005
    )
    assert examples["vago-colbert"]["matrix"].shape == (3, 5)
    np.testing.assert_allclose(
        examples["vector-spaces"]["scores"].ravel(), examples["dense"]["scores"]
    )


def test_signal_scores(examples: dict[str, dict[str, Any]]) -> None:
    """Verify published calculations against the underlying vector operations."""
    dense = examples["dense"]
    sparse = examples["sparse"]
    multi = examples["multivector"]
    assert sparse["a"] == pytest.approx([0.86, 0.30, 0.80])
    assert sparse["pooled"][[7, 9]] == pytest.approx([0.86, 0.30])

    def pairs(v: list[float]) -> dict[int, float]:
        """Drop zero weights and retain vocabulary positions as sparse keys."""
        return {i: x for i, x in enumerate(v) if x}

    scores = np.array(
        [
            [similarity("dense", dense["q"], d) for d in dense["D"]],
            [similarity("sparse", pairs(sparse["q"]), pairs(d)) for d in sparse["D"]],
            [similarity("multivector", multi["Q"], multi[k]) for k in "ABC"],
        ]
    )
    for row, chapter in zip(scores, (dense, sparse, multi), strict=True):
        np.testing.assert_allclose(row, chapter["scores"])
    np.testing.assert_allclose(scores, examples["hybrid"]["signals"])
    for row in scores:
        assert (
            "| " + " | ".join(f"{x:.2f}" for x in row) + " |"
            in (ROOT / "retrieval/hybrid.md").read_text()
        )
    assert multi["matrices"][0].max(axis=1) == pytest.approx([0.95, 0.80, 0.90])


@pytest.mark.parametrize("weighted", [False, True])
def test_published_fusion(examples: dict[str, dict[str, Any]], weighted: bool) -> None:
    """Reproduce the published weighted or unweighted fusion ranking."""
    plain = "reciprocal-rank-fusion"
    chapter = "weighted-rrf" if weighted else plain
    rankings = [["ABC"[i] for i in order] for order in examples["hybrid"]["orders"]]
    weights: tuple[float, ...] = ()
    if weighted:
        (config,) = block(ROOT / "fusion/weighted-rrf.md", "yaml")
        settings = load_engine_settings(
            "configurations/mixed.yaml",
            overrides=yaml.safe_load(config)
            | {"embedding": {"trust_remote_code": True}},
        )
        weights = tuple(
            settings.search.weights[k] for k in ("dense", "sparse", "multivector")
        )
    fused = ReciprocalRank(weights).rank(rankings, 3)
    assert "".join(key for key, _ in fused) == ("BAC" if weighted else "ABC")
    expected = dict(fused)
    for i, row in enumerate(table("fusion/" + plain)):
        key = row[0]
        assert [int(r) for r in row[1:4]] == [
            ranking.index(key) + 1 for ranking in rankings
        ]
        assert examples[chapter]["scores"][i] == pytest.approx(expected[key])
        if not weighted:
            assert row[-1] == f"{expected[key]:.6f}"
    rows = table("fusion/weighted-rrf")
    assert len(rows) == len(table("fusion/" + plain)) == 3
    for key, base, boost in rows:
        assert (boost if weighted else base) == f"{expected[key]:.6f}"


def test_bm25_and_source_passages(examples: dict[str, dict[str, Any]]) -> None:
    """Verify lexical scores and their source passages against the handbook."""
    corpus = {c.id: c for c in generate()[0]}
    docs = []
    for _, key, content in table("README"):
        docs.append(corpus[key])
        assert content == docs[-1].content.replace(" | ", " — ")
    result = baseline(docs, [dict(text="V2 battery", filters={})], 3)
    assert result["rankings"] == [
        [docs[i].key for i in np.argsort(-examples["bm25"]["scores"])]
    ]
    assert examples["bm25"]["scores"] == pytest.approx(
        [float(r[1]) for r in table("retrieval/bm25")], abs=0.00005
    )


def test_evaluation(examples: dict[str, dict[str, Any]]) -> None:
    """Recompute the published evaluation metrics from example judgments."""
    e = examples["ranking-metrics"]
    assert metrics("CAB", "AB", 3) == pytest.approx(
        dict(precision=e["precision"], recall=e["recall"], mrr=e["rr"], ndcg=e["ndcg"])
    )
    assert round(e["ndcg"], 4) == 0.6934
    at_two = metrics("CAB", "AB", 2)
    assert at_two["precision"] == at_two["recall"] == 0.5


def test_links_and_figures() -> None:
    """Check local chapter links and reproducibility of generated figures."""
    contents = (ROOT / "README.md").read_text()
    assert "(docs/theory/README.md)" in Path("README.md").read_text()
    images = set()
    for path in ROOT.rglob("*.md"):
        if path != ROOT / "README.md":
            assert f"({path.relative_to(ROOT)})" in contents
        for href in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if href.startswith("https://"):
                continue
            target = path.parent / href.split("#")[0]
            assert target.exists(), (path, target)
            if target.suffix == ".svg":
                images.add(target.resolve())
    expected = figures()
    assert images == {
        (ROOT / "assets" / (name + ".svg")).resolve() for name in expected
    }
    for name, svg in expected.items():
        assert (ROOT / "assets" / (name + ".svg")).read_text() == svg
        assert (
            ElementTree.fromstring(svg).find("{http://www.w3.org/2000/svg}title")
            is not None
        )
