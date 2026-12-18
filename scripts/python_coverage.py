"""Audit Python documentation and signatures without importing optional providers."""

import argparse
import ast
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
type Function = ast.FunctionDef | ast.AsyncFunctionDef


@dataclass(frozen=True)
class Check:
    """Identify a single coverage requirement and its source location."""

    category: str
    line: int
    name: str
    covered: bool


def signature(node: Function, method: bool) -> Iterator[Check]:
    """Inspect every parameter kind and the declared result of a named function."""
    args = node.args
    positional = [*args.posonlyargs, *args.args]
    static = any(
        isinstance(d, ast.Name) and d.id == "staticmethod" for d in node.decorator_list
    )
    if method and not static and positional and positional[0].arg in {"self", "cls"}:
        positional.pop(0)
    complete = node.returns is not None
    for arg in [*positional, args.vararg, *args.kwonlyargs, args.kwarg]:
        if arg is not None:
            present = arg.annotation is not None
            complete &= present
            yield Check("parameters", arg.lineno, f"{node.name}.{arg.arg}", present)
    yield Check("returns", node.lineno, node.name, node.returns is not None)
    yield Check("full signatures", node.lineno, node.name, complete)


def inspect_source(path: Path) -> Iterator[Check]:
    """Include nested definitions and exempt only empty package markers."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    if path.name == "__init__.py" and not tree.body:
        return
    yield Check("module docs", 1, path.name, bool(ast.get_docstring(tree)))
    methods = {
        item
        for cls in ast.walk(tree)
        if isinstance(cls, ast.ClassDef)
        for item in cls.body
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            yield Check(
                "class docs", node.lineno, node.name, bool(ast.get_docstring(node))
            )
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            yield Check(
                "function docs", node.lineno, node.name, bool(ast.get_docstring(node))
            )
            yield from signature(node, node in methods)


def sources() -> Iterator[Path]:
    """Use Ruff discovery so new files are checked even before the first commit."""
    ruff = Path(sys.executable).with_name("ruff")
    files = subprocess.check_output(
        [str(ruff), "check", "--show-files", "."], cwd=ROOT, text=True
    )
    for line in files.splitlines():
        if line.endswith(".py"):
            yield Path(line)


def report(paths: Iterator[Path]) -> bool:
    """Print missing definitions and per-category coverage, failing closed on empty input."""
    totals: Counter[str] = Counter()
    covered: Counter[str] = Counter()
    for path in paths:
        for check in inspect_source(path):
            totals[check.category] += 1
            if check.covered:
                covered[check.category] += 1
            elif check.category != "full signatures":
                label = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
                print(f"{label}:{check.line} missing {check.category} ({check.name})")
    for category, total in totals.items():
        count = covered[category]
        print(f"{category:20} {count}/{total} ({count / total:.1%})")
    return bool(totals) and covered == totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail on missing documentation or annotations",
    )
    args = parser.parse_args()
    passed = report(sources())
    if args.check and not passed:
        raise SystemExit(1)
