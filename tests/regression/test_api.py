"""Protect client compatibility across ingestion and search."""

from fastapi.testclient import TestClient

from retrieval_engine.api.app import create_app


def test_round_trip() -> None:
    """Verify HTTP ingestion and retrieval through a complete round trip."""
    with TestClient(create_app()) as c:
        assert c.get("/openapi.json").status_code == 200
        payload = {
            "docs": [{"page_content": "moon", "metadata": {"language": "en"}}],
            "ids": ["custom-id"],
        }
        assert c.post("/upload", json=payload).json()["inserted"] == 1
        assert c.post("/upload", json=payload).json()["inserted"] == 0
        response = c.post(
            "/retrieve",
            json={
                "query": "moon",
                "k": 1,
                "filt": {"language": "en"},
                "similarity_scores": True,
            },
        )
        assert response.json()["docs"][0]["id"] == "custom-id"
        assert (
            c.post(
                "/v1/retrieve", json={"query": "moon", "filters": {"unknown": "x"}}
            ).status_code
            == 422
        )
        assert c.post("/v1/context?budget=1", json={"query": "moon"}).json()[
            "truncated"
        ]
        assert (
            c.post("/v1/chunks", json={"chunks": [{"private": "secret"}]}).status_code
            == 422
        )
