"""Expose local workflows and server entry points to shell users."""

from __future__ import annotations

import argparse
import asyncio
import json
from argparse import Namespace
from dataclasses import asdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..bootstrap.engine import RetrievalEngine


def main() -> None:
    """Dispatch the selected command after validating its configuration."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile")
    parser.add_argument("--env-file")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("serve", "mcp", "demo", "ingest", "search", "validate"):
        cmd = sub.add_parser(name)
        if name == "serve":
            cmd.add_argument("--host", default="127.0.0.1")
        if name in ("ingest", "validate", "demo"):
            cmd.add_argument("file")
            cmd.add_argument(
                "--kind", choices=["documents", "chunks", "legacy"], default="chunks"
            )
            cmd.add_argument("--quarantine", action="store_true")
        if name in ("demo", "search"):
            cmd.add_argument("query")
    args = parser.parse_args()
    from ..config.loading import load_engine_settings

    if args.command == "mcp":
        from ..bootstrap.mcp import run_server

        return run_server(args.profile, args.env_file)
    from ..bootstrap.engine import RetrievalEngine

    settings = load_engine_settings(args.profile, env_file=args.env_file)
    if args.command == "serve":
        if (
            args.host not in ("127.0.0.1", "localhost", "::1")
            and not settings.api.grants
        ):
            parser.error("Network binding requires grants")
        import uvicorn

        from ..api.app import create_app

        uvicorn.run(
            create_app(lambda: RetrievalEngine(settings)),
            host=args.host,
            port=settings.api.port,
            access_log=False,
        )
        return
    if args.command in ("search", "ingest") and settings.index.provider == "memory":
        parser.error("Use demo for memory or use the running API")
    asyncio.run(run(RetrievalEngine(settings), args))


async def run(instance: RetrievalEngine, args: Namespace) -> None:
    """Run a local ingestion or retrieval command inside the engine lifetime."""
    from ..adapters.sources.files import records
    from ..domain.retrieval.query import RetrievalQuery

    async with instance as engine:
        if hasattr(args, "file"):
            errors: list[dict[str, str | int]] = []
            source = records(
                args.file,
                args.kind,
                errors if args.quarantine else None,
                splitter=engine.splitter,
            )
            async for result in engine.ingestion.stream(
                source, validate=args.command == "validate"
            ):
                print(json.dumps(asdict(result)), flush=True)
            if errors:
                print(json.dumps(errors))
                raise SystemExit(2)
        if hasattr(args, "query"):
            print(
                json.dumps(
                    asdict(await engine.retrieve(RetrievalQuery(args.query))), indent=2
                )
            )


if __name__ == "__main__":
    main()
