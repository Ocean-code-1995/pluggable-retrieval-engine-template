import secrets
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from .access import engine, principal
from .routes import admin, browse, ingestion, retrieval


def create_app(factory=None):
    @asynccontextmanager
    async def lifespan(app):
        if factory is None:
            from ..bootstrap.engine import RetrievalEngine

            instance = RetrievalEngine.from_config()
        else:
            instance = factory()
        async with instance as e:
            app.state.engine = e
            key = e.settings.api.cursor_key
            app.state.key = (
                key.get_secret_value().encode() if key else secrets.token_bytes(32)
            )
            yield

    app = FastAPI(title="Retrieval Engine", version="1.0", lifespan=lifespan)

    @app.middleware("http")
    async def request_log(request: Request, call_next):
        request.state.id = secrets.token_hex(12)
        t = time.monotonic()
        try:
            response = await call_next(request)
        except Exception:
            response = JSONResponse({"detail": "service_unavailable"}, 503)
        response.headers["X-Request-ID"] = request.state.id
        request.app.state.engine.metrics.request(
            request.state.id, response.status_code, time.monotonic() - t
        )
        return response

    @app.exception_handler(LookupError)
    async def missing(request, exc):
        return JSONResponse({"detail": "not_found"}, 404)

    @app.exception_handler(ValueError)
    @app.exception_handler(ValidationError)
    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        fields = (
            [list(x["loc"]) for x in exc.errors()] if hasattr(exc, "errors") else []
        )
        code = (
            str(exc)
            if str(exc)
            in {
                "invalid_token_count",
                "input_too_large",
                "token_limit_exceeded",
                "unsupported_filter",
                "missing_chunk_key",
                "ordering_unavailable",
                "stale_revision",
                "unsupported_replacement",
                "id_conflict",
                "invalid_cursor",
            }
            else "invalid_request"
        )
        return JSONResponse(
            {"detail": code, "fields": fields},
            409
            if code in ("stale_revision", "unsupported_replacement", "id_conflict")
            else 422,
        )

    @app.get("/")
    @app.get("/health/live")
    async def live():
        return {"status": "ok"}

    @app.get("/health/ready")
    async def ready(e=Depends(engine)):
        if hasattr(e.index, "client"):
            await e.index.client.get_collection(e.index.name)
        return {"status": "ready"}

    @app.get("/info")
    @app.get("/v1/info")
    async def info(e=Depends(engine), user=Depends(principal)):
        ordered, outlined = await e.index.structure(user.sources)
        tools = [
            "list_knowledge_sources",
            "search_knowledge",
            "search_by_metadata",
            "get_chunk",
            "get_document_metadata",
        ]
        if ordered:
            tools.append("get_neighboring_chunks")
        if outlined:
            tools.append("get_document_sections")
        return dict(
            tools=tools,
            strategy=e.settings.search.strategy,
            scopes=user.scopes,
            representations=e.encoder.specification.representations,
            replacement=hasattr(e.index, "replace"),
            max_top_k=e.settings.search.max_top_k,
        )

    for router in (retrieval.router, ingestion.router, browse.router, admin.router):
        app.include_router(router)
    return app
