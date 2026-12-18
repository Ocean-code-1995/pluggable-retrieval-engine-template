"""Check or publish canonical skills without erasing unrecognized files."""

import argparse
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def inventory(directory: Path) -> dict[Path, bytes]:
    """Read a skill tree by relative path while rejecting symbolic links."""
    if directory.parent.is_symlink() or directory.is_symlink():
        raise ValueError("Expected regular skill directories")
    result = {}
    for path in directory.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink {path}")
        if path.is_file():
            result[path.relative_to(directory)] = path.read_bytes()
    return result


def sync(root: Path, write: bool = False) -> None:
    """Validate canonical skills and optionally refresh their managed copies."""
    source = root / ".agents/skills"
    target = root / ".claude/skills"
    originals = inventory(source)
    copies = inventory(target)
    names = {f.parts[0] for f in originals}
    if not names:
        raise ValueError("No canonical skills")
    for name in sorted(names):
        text = originals.get(Path(name) / "SKILL.md", b"").decode("utf-8")
        header, sep, body = text.removeprefix("---\n").partition("\n---\n")
        if (
            not text.startswith("---\n")
            or not sep
            or not body.strip()
            or not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", name)
        ):
            raise ValueError(f"Invalid skill {name}")
        meta = yaml.safe_load(header)
        if (
            not isinstance(meta, dict)
            or meta.get("name") != name
            or not isinstance(meta.get("description"), str)
            or not meta["description"].strip()
        ):
            raise ValueError(f"Check name and description in {name}")
        for href in re.findall(r"\]\(([^) #]+)", body):
            if not href.startswith("https://") and not (source / name / href).exists():
                raise ValueError(f"Broken reference in {name}: {href}")
    extra = copies.keys() - originals.keys()
    if extra:
        raise ValueError(f"Review extra Claude files manually: {sorted(extra)}")
    changed = [p for p, data in originals.items() if copies.get(p) != data]
    if changed and not write:
        raise ValueError(f"Run make sync-skills for {sorted(changed)}")
    for path in changed:
        (target / path).parent.mkdir(parents=True, exist_ok=True)
        (target / path).write_bytes(originals[path])
    print(f"{len(names)} skills verified, {len(changed)} files synchronized")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    try:
        sync(ROOT, parser.parse_args().write)
    except ValueError as exc:
        parser.error(str(exc))
