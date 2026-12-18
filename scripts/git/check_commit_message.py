"""Check a commit file, a single subject or all subjects introduced by a PR."""

import argparse
import re
import subprocess
from pathlib import Path

PATTERN = re.compile(
    r"(?:feat|fix|docs|infra|chore|refactor|perf|build|test|ci)(?:\([a-z0-9]+(?:-[a-z0-9]+)*\))?!?: [a-z]\S*(?: [^\s]+)*"
)


def check(subject: str) -> None:
    """Validate a conventional subject against the repository's commit rules."""
    if (
        subject.endswith(".")
        or len(subject) > 72
        or not subject.isprintable()
        or not PATTERN.fullmatch(subject)
    ):
        raise ValueError(
            "Expected type(scope): lowercase imperative summary, at most 72 characters"
        )


def check_range(base: str, head: str) -> None:
    """Check the commit subjects introduced by a branch."""
    if not all(re.fullmatch(r"[a-f0-9]{40}", ref) for ref in (base, head)):
        raise ValueError("Expected full Git commit hashes")
    lines = subprocess.check_output(
        ["git", "log", "--no-merges", "--format=%H %s", f"{base}..{head}"], text=True
    )
    for line in lines.splitlines():
        sha, _, subject = line.partition(" ")
        try:
            check(subject)
        except ValueError as exc:
            raise ValueError(f"{sha[:12]} {exc}") from exc


def main() -> None:
    """Read the requested subject or commit range and enforce the convention."""
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("file", nargs="?", type=Path)
    args.add_argument("--subject")
    args.add_argument("--range", nargs=2, metavar=("BASE", "HEAD"))
    options = parser.parse_args()
    try:
        if options.range:
            check_range(*options.range)
        elif options.file:
            if (
                options.file.name == "COMMIT_EDITMSG"
                and subprocess.run(
                    ["git", "rev-parse", "--verify", "--quiet", "MERGE_HEAD"],
                    stdout=subprocess.DEVNULL,
                ).returncode
                == 0
            ):
                return
            check(options.file.read_text(encoding="utf-8").partition("\n")[0])
        else:
            check(options.subject)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
