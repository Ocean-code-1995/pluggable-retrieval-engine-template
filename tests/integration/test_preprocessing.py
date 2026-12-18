"""Verify that the synthetic source corpus can reproduce its prepared data."""

from pathlib import Path
from shutil import copytree

from evaluation.datasets import read_dataset
from examples.datasets.schema import resolve
from examples.preprocessing.export_chunks import export
from examples.preprocessing.pipeline import generate


def test_rebuild(tmp_path: Path) -> None:
    """Rebuild synthetic preprocessing outputs and compare them with fixtures."""
    original = resolve("northstar")
    root = copytree(original, tmp_path / "northstar")
    generate(root)
    export(root)
    assert read_dataset(root) == read_dataset(original)
    for path in (root / "processed").iterdir():
        assert path.read_bytes() == (original / "processed" / path.name).read_bytes()
