import json

import numpy as np
import pytest

from evaluation.benchmark import corpus
from evaluation.experiments.exact import Exact
from evaluation.experiments.runner import run
from evaluation.experiments.specification import Suite, load


def test_advanced():
    chunks, queries = corpus("northstar_advanced")
    ids = {c.id for c in chunks}
    assert len(ids) == 1000 and len(queries) == 200
    assert sum(not q["relevant"] for q in queries) == 20
    assert sum(len(q["relevant"]) == 2 for q in queries) == 40
    assert all(set(q["relevant"]) <= ids for q in queries)
    assert len(load("embedding_comparison").experiments) == 12


def test_variable_length_maxsim():
    chunks = corpus("northstar_advanced")[0][:2]
    rows = [
        {"multivector": np.array(v, dtype=np.float32)}
        for v in [[[1, 0]], [[1, 0], [0, 1]]]
    ]
    index = Exact(chunks, rows, "multivector")
    assert index.rank([[1, 0], [0, 1]], {}, 2) == [chunks[1].key, chunks[0].key]
    assert index.rank([[1, 0]], {"language": "de"}, 2) == []


def test_report_replay(tmp_path):
    path = tmp_path / "test"
    suite = Suite(experiments=[{"name": "lexical", "sources": ["bm25"]}])
    run("northstar", suite, path)
    original = (path / "comparison.csv").read_bytes()
    run("northstar", suite, path, True)
    assert original == (path / "comparison.csv").read_bytes()
    data = json.loads((path / "bm25.json").read_text())
    data["dataset"] = "other"
    (path / "bm25.json").write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Mismatched"):
        run("northstar", suite, path, True)
