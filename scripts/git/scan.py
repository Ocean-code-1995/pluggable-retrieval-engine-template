"""Use the same detector on hook paths and a complete local source checkout."""

import os
import subprocess
import sys
from collections.abc import Iterable
from itertools import batched
from pathlib import Path

# Only these public model identifiers and pinned Hugging Face revisions.
PUBLIC = (
    r"^(?:5617a9f61b028005a4858fdac845db406aefb181|66380d2ade3b5027bba83bdcdba052d0bb86dcdb"
    r"|VAGOsolutions/SauerkrautLM-MoEdernColBERT-115M|SauerkrautLM-MoEdernColBERT-115M)$"
)


def scan(files: Iterable[str]) -> None:
    """Scan file batches using the same exclusions as the repository hook."""
    detector = Path(sys.executable).with_name("detect-secrets-hook")
    for group in batched(files, 100):
        subprocess.run(
            [str(detector), "-c", "2", "--exclude-secrets", PUBLIC, "--", *group],
            check=True,
        )


if __name__ == "__main__":
    files = sys.argv[1:]
    if not files:
        paths = subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"]
        )
        files = [os.fsdecode(p) for p in paths.split(b"\0") if p]
    scan([f for f in files if not Path(f).is_symlink() and Path(f).is_file()])
