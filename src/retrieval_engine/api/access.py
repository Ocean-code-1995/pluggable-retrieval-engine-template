"""Resolve HTTP credentials and enforce per-source permissions."""

from dataclasses import dataclass
from secrets import compare_digest
from typing import cast

from fastapi import HTTPException, Request

from ..bootstrap.engine import RetrievalEngine

type RequestEngine = RetrievalEngine


@dataclass
class Principal:
    """Carry the authenticated caller's identity, scopes and readable sources."""

    name: str
    sources: tuple[str, ...]
    scopes: tuple[str, ...]

    def require(self, scope: str, source: str | None = None) -> tuple[str, ...]:
        """Check the operation and narrow access to the requested connector."""
        if scope not in self.scopes:
            raise HTTPException(403, "forbidden")
        if source is not None and not source.strip():
            raise HTTPException(422, "invalid_source")
        if source and "*" not in self.sources and source not in self.sources:
            raise HTTPException(404, "not_found")
        return (source,) if source else self.sources


def principal(request: Request) -> Principal:
    """Resolve a bearer grant or the restricted local development identity."""
    cfg = request.app.state.engine.settings.api
    if not cfg.grants:
        if request.headers.get("authorization") or (
            request.client
            and request.client.host not in ("127.0.0.1", "::1", "testclient")
        ):
            raise HTTPException(401, "grants_required")
        return Principal(
            "local", ("*",), ("search", "chunks", "documents", "sources", "write")
        )
    auth = request.headers.get("authorization", "")
    for name, g in cfg.grants.items():
        if compare_digest(
            auth.encode(), ("Bearer " + g.token.get_secret_value()).encode()
        ):
            return Principal(name, g.sources, g.scopes)
    raise HTTPException(401, "unauthorized")


def engine(request: Request) -> RetrievalEngine:
    """Retrieve the engine owned by the active application lifespan."""
    return cast(RetrievalEngine, request.app.state.engine)
