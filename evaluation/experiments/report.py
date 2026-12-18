"""Turn measured resource use and retrieval quality into benchmark tables."""

import csv
import html
import json
from pathlib import Path
from typing import Any

from .comparison import timing


def write(path: Path, rows: list[dict[str, Any]], resources: dict[str, Any]) -> None:
    """Write human-readable benchmark comparisons and resource measurements."""
    (path / "metrics.json").write_text(
        json.dumps(dict(experiments=rows, workers=resources), indent=2)
    )
    with (path / "comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    columns = [
        "name",
        "sources",
        "recall@1",
        "recall@3",
        "recall@5",
        "recall@10",
        "mrr@10",
        "ndcg@5",
        "ndcg@10",
        "false_positives",
    ]
    table = [columns] + [
        [f"{r[k]:.4f}" if isinstance(r[k], float) else str(r[k]) for k in columns]
        for r in rows
    ]
    md = ["| " + " | ".join(row) + " |" for row in table]
    md.insert(1, "|" + "---|" * len(columns))
    title = "Synthetic retrieval comparison"
    note = f"Quality uses answerable questions. False positives count unsupported queries returning any hit out of {rows[0]['unsupported']}."
    (path / "report.md").write_text("\n".join(["# " + title, "", note, "", *md, ""]))
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(v)}</td>" for v in row) + "</tr>"
        for row in table
    )
    (path / "report.html").write_text(
        f'<!doctype html><meta charset="utf-8"><title>{title}</title><style>body{{font:16px system-ui;margin:4%}}td{{padding:.5em}}tr:nth-child(odd){{background:#edf6fb}}tr:first-child{{font-weight:bold}}</style><h1>{title}</h1><p>{note}</p><table>{body}</table>'
    )
    print("\n".join(md))


def summarize(result: dict[str, Any]) -> dict[str, Any]:
    """Extract worker measurements used in the comparison report."""
    return {
        k: v for k, v in result.items() if k not in ("rankings", "timings_ms")
    } | timing(result["timings_ms"])
