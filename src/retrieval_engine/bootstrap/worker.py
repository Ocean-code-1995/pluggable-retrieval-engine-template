"""Reserve stdout for one JSON reply per request."""

import asyncio
import json
import sys
from contextlib import redirect_stdout

from ..config.embeddings.embedded import Embedded
from .embeddings import build_encoder


async def main() -> None:
    """Serve newline-delimited inference requests inside a model environment."""
    with redirect_stdout(sys.stderr):
        encoder = build_encoder(Embedded.model_validate_json(sys.stdin.readline()))
        try:
            for line in sys.stdin:
                try:
                    reply: object = await encoder.encode(**json.loads(line))
                except ValueError as exc:
                    reply = {"error": str(exc)}
                print(
                    json.dumps(reply, allow_nan=False), file=sys.__stdout__, flush=True
                )
        finally:
            await encoder.close()


if __name__ == "__main__":
    asyncio.run(main())
