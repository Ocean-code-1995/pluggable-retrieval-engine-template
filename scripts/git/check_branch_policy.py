"""Enforce the repository's single-main workflow locally and in pull requests."""

import argparse
import re
import subprocess


def check(branch: str, base: str) -> None:
    """Require a recognized short-lived branch targeting main."""
    if base != "main":
        raise ValueError("Target main")
    if not re.fullmatch(
        r"(?:feature|fix|docs|test|perf|refactor|chore)/[a-z0-9]+(?:-[a-z0-9]+)*",
        branch,
    ):
        raise ValueError(
            "Use a short-lived working branch such as test/score-tests or fix/token-limit"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--head")
    parser.add_argument("--base", default="main")
    args = parser.parse_args()
    branch = (
        args.head
        if args.head is not None
        else subprocess.check_output(
            ["git", "branch", "--show-current"], text=True
        ).strip()
    )
    try:
        check(branch, args.base)
    except ValueError as exc:
        parser.error(str(exc))
