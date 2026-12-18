"""Keep contributor workflows, skills and diagram sources consistent."""

import json
from pathlib import Path

import pytest
import yaml

from scripts.agents.sync_skills import sync
from scripts.git.check_branch_policy import check as branch
from scripts.git.check_commit_message import check as subject


@pytest.mark.parametrize(
    "name",
    [
        "feature/one",
        "fix/search-2",
        "docs/guide",
        "test/rank",
        "refactor/index",
        "chore/ci",
        "perf/maxsim",
    ],
)
def test_working_branches(name: str) -> None:
    """Accept supported working branch names."""
    branch(name, "main")
    with pytest.raises(ValueError):
        branch(name, "develop")


@pytest.mark.parametrize(
    "name",
    [
        "main",
        "develop",
        "feat/model",
        "docs/one_two",
        "codex/search-2",
        "feature/one--two",
        "fix/bad/slug",
        "docs/X",
        "",
    ],
)
def test_branch_rejections(name: str) -> None:
    """Reject malformed or reserved branch names."""
    with pytest.raises(ValueError):
        branch(name, "main")


def test_commit_subjects() -> None:
    """Exercise accepted and rejected commit subject conventions."""
    for line in [
        "feat(api)!: require revision",
        "fix: correct filters",
        "build: package sdk",
        "perf(index-v2): batch rows",
        "docs: " + "x" * 66,
    ]:
        subject(line)
    for line in [
        "Docs: update",
        "codex/search-2",
        "codex: add search",
        "wip: changes",
        "fix: Repair scope",
        "test: ",
        "docs: " + "x" * 67,
        "fix(foo_bar): retry",
        "ci: run\ncommands",
        "feat: add.",
    ]:
        with pytest.raises(ValueError):
            subject(line)


def test_sync_preserves_unmanaged_files(tmp_path: Path) -> None:
    """Verify that skill synchronization preserves unmanaged files."""
    rel = Path("skills/example/SKILL.md")
    source = tmp_path / ".agents" / rel
    copy = tmp_path / ".claude" / rel
    source.parent.mkdir(parents=True)
    source.write_text(
        "---\nname: example\ndescription: Check example input\n---\n# Example\n"
    )
    with pytest.raises(ValueError, match="sync-skills"):
        sync(tmp_path)
    sync(tmp_path, True)
    sync(tmp_path)
    copy.write_text("changed")
    with pytest.raises(ValueError, match="sync-skills"):
        sync(tmp_path)
    sync(tmp_path, True)
    assert source.read_bytes() == copy.read_bytes()
    extra = copy.with_name("custom.md")
    extra.write_text("mine")
    with pytest.raises(ValueError, match="extra"):
        sync(tmp_path, True)
    assert extra.read_text() == "mine"


def test_skill_inventory() -> None:
    """Check generated skill copies and links from the contributor instructions."""
    sync(Path.cwd())
    guide = Path("AGENTS.md").read_text()
    for path in Path(".agents/skills").glob("*/SKILL.md"):
        assert f"({path.as_posix()})" in guide


def test_workflows() -> None:
    """Check workflow permissions, jobs and manual benchmark triggers."""
    for path in Path(".github/workflows").glob("*.yml"):
        workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        assert workflow["permissions"] == {"contents": "read"}
        assert workflow["jobs"]
        if path.stem == "benchmark-manual":
            assert set(workflow["on"]) == {"workflow_dispatch"}
            assert (
                workflow["on"]["workflow_dispatch"]["inputs"]["reviewed_models"][
                    "default"
                ]
                == "false"
            )
            assert "inputs.reviewed_models" in workflow["jobs"]["benchmark"]["if"]


def test_editable_diagram() -> None:
    """Validate editable diagram structure and the presence of its preview."""
    source = Path("docs/architecture/assets/overview/retrieval.excalidraw")
    scene = json.loads(source.read_text())
    assert scene["type"] == "excalidraw" and scene["version"] == 2
    elements = scene["elements"]
    assert len(set(e["id"] for e in elements)) == len(elements)
    assert {"text", "arrow", "rectangle"} <= {e["type"] for e in elements}
    assert source.with_suffix(".png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
