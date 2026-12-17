import json
from shutil import copytree

from examples.datasets.demo import demo, snapshots
from examples.datasets.schema import resolve
from examples.preprocessing.export_chunks import export


def reference(tmp_path):
    root = copytree(resolve("northstar"), tmp_path / "northstar")
    export(root)
    return root, {
        p.name: json.loads(p.read_bytes()) for p in (root / "expected").glob("*.json")
    }


async def test_word_to_evidence(tmp_path):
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
