"""Check source precedence and rejection of incompatible engine settings."""

from pathlib import Path

import pytest
from pytest import MonkeyPatch

from retrieval_engine.config.ingestion import Ingestion
from retrieval_engine.config.loading import load_engine_settings, load_mcp_settings


def test_sources(monkeypatch: MonkeyPatch, tmp_path: Path) -> None:
    """Exercise configuration precedence and sanitized validation errors."""
    name = "RETRIEVAL__INGESTION__BATCH_SIZE"
    profile = tmp_path / "profile"
    profile.write_text("ingestion: {batch_size: 10, deduplication: false}")
    env = tmp_path / "dotenv"
    env.write_text(name + "=20")

    def read(*, overrides: dict[str, object] | None = None) -> Ingestion:
        """Reload the fixture with caller-supplied configuration options."""
        return load_engine_settings(
            profile, env_file=env, secrets=tmp_path, overrides=overrides
        ).ingestion

    assert read().batch_size == 20
    (tmp_path / name).write_text("30")
    assert read().batch_size == 30
    monkeypatch.setenv(name, "40")
    assert read().batch_size == 40 and not read().deduplication
    assert read(overrides={"ingestion": {"batch_size": 50}}).batch_size == 50
    monkeypatch.setenv(name + "TYPO", "sensitive")
    with pytest.raises(ValueError) as err:
        read()
    assert "sensitive" not in str(err.value)
    monkeypatch.setenv("MCP__AUTHENTICATION__TOKEN", "example")
    assert load_mcp_settings("configurations/stdio.yaml").server.port == 8080


@pytest.mark.parametrize(
    "value",
    [
        {"embedding": {"runtime": "remote"}},
        {"embedding": {"runtime": "hosted"}},
        {"api": {"port": 0}},
        {"search": {"max_top_k": 2}},
        {"index": {"provider": "memory", "port": 10}},
    ],
)
def test_bad(value: dict[str, object]) -> None:
    """Reject incomplete providers and incompatible settings."""
    with pytest.raises(ValueError):
        load_engine_settings(overrides=value)
