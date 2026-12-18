"""Test inference network contracts without external model calls."""

import httpx
import pytest
from pytest import MonkeyPatch

from retrieval_engine.adapters.embeddings.hosted.openai_compatible import HostedClient
from retrieval_engine.adapters.embeddings.remote.client import RemoteClient
from retrieval_engine.bootstrap.embeddings import CheckedEncoder
from retrieval_engine.config.loading import load_engine_settings


@pytest.mark.parametrize("mode", ["remote", "hosted"])
async def test_network(mode: str, monkeypatch: MonkeyPatch) -> None:
    """Verify hosted and remote encoding against simulated HTTP responses."""
    import tiktoken

    monkeypatch.setattr(
        tiktoken,
        "get_encoding",
        lambda name: type("Counter", (), {"encode_ordinary": str.split}),
    )
    s = load_engine_settings(
        overrides={
            "embedding": dict(
                runtime=mode,
                model="test",
                revision="rev",
                endpoint="https://example.test/",
                dimension=2,
                api_key="test",  # pragma: allowlist secret
                tokenizer="test",
            )
        }
    ).embedding

    def respond(request: httpx.Request) -> httpx.Response:
        """Return a successful provider response for the intercepted request."""
        assert request.headers["authorization"] == "Bearer test"
        return httpx.Response(
            200,
            json=dict(
                revision="rev",
                truncated=False,
                vectors=[[3, 4]],
                model="test",
                data=[{"embedding": [3, 4], "index": 0}],
            ),
        )

    assert s.runtime in ("hosted", "remote")
    transport = httpx.MockTransport(respond)
    client = (
        HostedClient(s, transport)
        if s.runtime == "hosted"
        else RemoteClient(s, transport)
    )
    encoder = CheckedEncoder(s, client)
    assert await encoder.encode(["moon"], query=True) == [{"dense": [0.6, 0.8]}]
    with pytest.raises(RuntimeError):
        await encoder.encode(["one", "two"], query=False)
    await encoder.close()


@pytest.mark.parametrize(
    "failure", ["timeout", "auth", "rate_limit", "size", "revision", "nonfinite"]
)
async def test_failure(failure: str) -> None:
    """Exercise provider failure classification, retry limits and cleanup."""
    s = load_engine_settings(
        "configurations/remote.yaml",
        overrides={"embedding": {"max_response_bytes": 512}},
    ).embedding
    assert s.runtime == "remote"
    attempts = 0

    def respond(request: httpx.Request) -> httpx.Response:
        """Simulate the selected network or response validation failure."""
        nonlocal attempts
        attempts += 1
        if failure == "timeout":
            raise httpx.ReadTimeout("slow")
        if failure == "auth":
            return httpx.Response(401)
        if failure == "rate_limit":
            return httpx.Response(429)
        if failure == "size":
            return httpx.Response(200, content=b" " * 513)
        return httpx.Response(
            200,
            json=dict(
                model=s.model,
                revision="x" if failure == "revision" else s.revision,
                truncated=False,
                vectors=[["NaN"]],
            ),
        )

    encoder = CheckedEncoder(s, RemoteClient(s, httpx.MockTransport(respond)))
    with pytest.raises(RuntimeError):
        await encoder.encode(["document"], query=False)
    assert attempts == (3 if failure in ("timeout", "rate_limit") else 1)
    await encoder.close()
