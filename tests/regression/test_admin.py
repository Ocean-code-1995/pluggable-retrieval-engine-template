"""Cover maintenance and document replacement authorization at the API boundary."""

import secrets
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from retrieval_engine import RetrievalEngine
from retrieval_engine.api.app import create_app


def test_administration(rows: list[dict[str, Any]], tmp_path: Path) -> None:
    """Exercise guarded administrative operations on a temporary snapshot."""
    token = secrets.token_urlsafe()
    path = tmp_path / "rebuild.json"
    settings = {
        "api": {
            "admin": True,
            "grants": {
                "operator": {
                    "sources": ["*"],
                    "token": token,
                    "scopes": ["admin", "write", "search"],
                }
            },
        },
        "ingestion": {"rebuild_file": str(path)},
    }
    with TestClient(
        create_app(lambda: RetrievalEngine.from_config(overrides=settings))
    ) as client:
        base = "/v1/admin/indexes/memory/"
        assert client.get(base + "stats").status_code == 401
        client.headers["Authorization"] = "Bearer " + token
        assert client.get("/v1/admin/indexes/wrong/stats").status_code == 404
        assert client.post(
            "/v1/chunks", json={"chunks": rows + [rows[0] | {"id": "other"}]}
        ).is_success
        assert len(client.post(base + "dedup-preview").json()["duplicates"]) == 1
        assert client.post(base + "dedup-apply").json()["deleted"] == 1
        path.write_text("[]")
        assert client.post(base + "rebuild").status_code == 422
        stats = client.get(base + "stats").json()
        assert stats["chunks"] == 3 and stats["metrics"]["counts"]["acknowledged"] == 4


def test_replacement(rows: list[dict[str, Any]]) -> None:
    """Check replacement semantics and stale revision rejection."""
    with TestClient(create_app()) as client:
        five = rows + [
            rows[0] | {"id": f"c{i}", "metadata": {"chunk_index": i}} for i in [3, 4]
        ]
        path = "/v1/documents/guide/chunks"
        assert client.put(path, json={"chunks": five}).is_success
        for c in rows:
            c["source"]["revision"] = "2"
        for _ in range(2):
            assert client.put(
                path, json={"chunks": rows}, headers={"If-Match": "1"}
            ).is_success
        assert (
            len(client.post("/v1/retrieve", json={"query": "hours"}).json()["hits"])
            == 3
        )
        assert client.get("/v1/chunks/c4?source_id=library").status_code == 404


def test_no_implicit_authorization() -> None:
    """Ensure administrative operations require explicit authorization."""
    with TestClient(create_app()) as client:
        assert (
            client.get(
                "/v1/info", headers={"Authorization": "Bearer unknown"}
            ).status_code
            == 401
        )
        assert (
            client.post(
                "/upload",
                json={"docs": [{"schema_version": "2.0", "page_content": "x"}]},
            ).status_code
            == 422
        )
