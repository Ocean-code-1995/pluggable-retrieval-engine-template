"""Coordinate live measurement and replay against a fixed corpus fingerprint."""

import argparse
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from evaluation.benchmark import corpus
from retrieval_engine.domain.documents.chunk import digest

from .bm25 import baseline
from .comparison import compare
from .report import summarize, write
from .specification import Suite, load
from .validation import check_rankings, check_worker


def run(dataset: str, suite: Suite, path: Path, replay: bool = False) -> None:
    """Run isolated benchmark workers or replay validated ranking artifacts."""
    data, queries = corpus(dataset)
    fingerprint = digest([queries, [c.citation for c in data]])
    by_key = {c.key: c for c in data}
    if len(by_key) != len(data) or len({c.id for c in data}) != len(data):
        raise ValueError("Nonunique corpus")
    path.mkdir(parents=True, exist_ok=replay)
    manifest = dict(
        dataset=dataset,
        digest=fingerprint,
        chunks=len(data),
        queries=len(queries),
        suite=suite.model_dump(),
    )
    sources = {s.split(".")[0] for e in suite.experiments for s in e.sources}
    rankings = {}
    resources = {}
    for model in sorted(sources):
        output = path / f"{model}.json"
        if not replay:
            if model == "bm25":
                output.write_text(
                    json.dumps(
                        dict(
                            dataset=fingerprint,
                            depth=suite.depth,
                            **baseline(data, queries, suite.depth),
                        )
                    )
                )
            else:
                subprocess.run(
                    [
                        f".venv-{model}/bin/python",
                        "-m",
                        "evaluation.experiments.worker",
                        model,
                        dataset,
                        str(suite.depth),
                        str(output),
                    ],
                    check=True,
                )
        result = json.loads(output.read_text())
        check_worker(result, fingerprint, suite.depth)
        resources[model] = summarize(result)
        if model == "bm25":
            rankings[model] = result["rankings"]
        else:
            rankings.update({f"{model}.{k}": v for k, v in result["rankings"].items()})
    check_rankings(rankings, queries, suite, by_key)
    manifest["workers"] = resources
    rows = []
    for exp in suite.experiments:
        row, details = compare(exp, suite.constant, queries, rankings, by_key)
        folder = path / "experiments" / exp.name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "details.json").write_text(
            json.dumps(details, indent=2, ensure_ascii=False)
        )
        rows.append(row)
    write(path, rows, resources)
    (path / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dataset", choices=["northstar", "northstar_advanced"], default="northstar"
    )
    parser.add_argument("--suite", default="embedding_comparison")
    parser.add_argument("--report", type=Path, nargs="?", const=Path("."))
    args = parser.parse_args()
    if args.report:
        if args.report == Path("."):
            completed = list(Path("storage/benchmarks").glob("*/manifest.json"))
            if not completed:
                parser.error("Run benchmark-suite first")
            args.report = max(completed, key=lambda file: file.stat().st_mtime).parent
        m = json.loads((args.report / "manifest.json").read_text())
        run(m["dataset"], Suite.model_validate(m["suite"]), args.report, True)
    else:
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        run(
            args.dataset,
            load(args.suite),
            Path("storage/benchmarks") / f"{stamp}-{args.dataset}",
        )
