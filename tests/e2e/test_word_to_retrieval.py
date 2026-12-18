"""Verify evidence provenance across the complete preprocessing pipeline."""

import json
from pathlib import Path
from shutil import copytree
from typing import Any

from examples.datasets.demo import demo, snapshots
from examples.datasets.schema import resolve
from examples.preprocessing.export_chunks import export


def reference(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    """Rebuild a disposable dataset and load its expected response snapshots."""
    root = copytree(resolve("northstar"), tmp_path / "northstar")
    export(root)
    return root, {
        p.name: json.loads(p.read_bytes()) for p in (root / "expected").glob("*.json")
    }


async def test_word_to_evidence(tmp_path: Path) -> None:
    """Trace Word passages through indexing, retrieval and agent evidence."""
    root, expected = reference(tmp_path)
    _, ranked, agent = await demo(root, "configurations/local.yaml")
    assert snapshots(ranked, agent) == expected
    _, ranked, agent = await demo(
        root,
        "configurations/local.yaml",
        "Wie viele Messwerte speichert der Atlas Mini?",
    )
    assert ranked.hits[0].source.uri == "documents/product_catalog.docx"
    assert "8.000" in agent.results[0].content
