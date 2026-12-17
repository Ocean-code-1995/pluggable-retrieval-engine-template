import pytest

from retrieval_engine.config.loading import load_engine_settings, load_mcp_settings


def test_sources(monkeypatch, tmp_path):
    name = "RETRIEVAL__INGESTION__BATCH_SIZE"
    profile = tmp_path / "profile"
    profile.write_text("ingestion: {batch_size: 10, deduplication: false}")
    env = tmp_path / "dotenv"
    env.write_text(name + "=20")

    def read(**kwargs):
        return load_engine_settings(
            profile, env_file=env, secrets=tmp_path, **kwargs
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
def test_bad(value):
    with pytest.raises(ValueError):
        load_engine_settings(overrides=value)
