"""Exercise documentation enforcement on synthetic files outside Git."""

from pathlib import Path

import pytest

from scripts.python_coverage import inspect_source, report


def test_private_nested_signatures(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Catch missing docs, variadic types and a nested async return annotation."""
    path = tmp_path / "sample.py"
    path.write_text(
        '''"""Exercise the audit."""
class _Adapter:
    def run(self, value: str, /, *args, limit, **kwargs) -> None:
        """Check the input."""
        async def _inner(self):
            pass
''',
        encoding="utf-8",
    )
    assert not report(iter([path]))
    output = capsys.readouterr().out
    for field in (
        "run.args",
        "run.limit",
        "run.kwargs",
        "_inner.self",
        "function docs (_inner)",
        "returns (_inner)",
        "class docs (_Adapter)",
    ):
        assert field in output
    assert "run.self" not in output


def test_package_markers(tmp_path: Path) -> None:
    """Exempt empty package markers and check packages containing exports."""
    path = tmp_path / "__init__.py"
    path.write_text("# package marker\n", encoding="utf-8")
    assert not list(inspect_source(path))
    assert not report(iter([]))
    path.write_text("from .client import Client\n", encoding="utf-8")
    assert not report(iter([path]))
    path.write_text(
        '"""Expose the SDK."""\nfrom .client import Client\n', encoding="utf-8"
    )
    assert report(iter([path]))
