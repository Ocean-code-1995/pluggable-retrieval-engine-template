"""Coordinate Word generation and passage export outside the engine."""

import argparse
from pathlib import Path

from examples.datasets.schema import load, resolve

from .export_chunks import export
from .generate_documents import build


def generate(root: Path) -> None:
    """Regenerate Word fixtures only for manifests marked synthetic."""
    m = load(root)
    if not m.synthetic:
        raise ValueError("Only synthetic datasets may be generated")
    for filename, lang in m.documents.files.items():
        outline = root / "source" / Path(filename).with_suffix(".txt")
        build(
            outline,
            root / m.documents.directory / filename,
            m.organization,
            lang,
            m.version,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["generate", "process"])
    parser.add_argument("dataset")
    args = parser.parse_args()
    root = resolve(args.dataset)
    (generate if args.operation == "generate" else export)(root)
