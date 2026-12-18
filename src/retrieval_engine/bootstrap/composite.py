"""Isolate incompatible model dependencies in dedicated worker processes."""

import asyncio
import json
import sys

from ..config.embeddings.composite import Composite
from ..config.embeddings.embedded import Embedded
from ..domain.embeddings.specification import CompositeSpec, Vector
from ..ports.embeddings.errors import EmbeddingError
from .specification import specification


class ModelProcess:
    """Serialize exchanges so cancelled reads cannot leak into subsequent requests."""

    def __init__(self, settings: Embedded) -> None:
        """Prepare a lazy subprocess and a lock for its inference stream."""
        self.settings = settings
        self.lock = asyncio.Lock()
        self.process: asyncio.subprocess.Process | None = None

    async def close(self) -> None:
        """Close the input stream and stop a worker that fails to exit promptly."""
        p, self.process = self.process, None
        if p and p.returncode is None:
            if p.stdin:
                p.stdin.close()
            try:
                await asyncio.wait_for(p.communicate(), 5)
            except TimeoutError:
                p.kill()
                await p.communicate()

    async def exchange(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Exchange one JSON batch and recover integer sparse token identifiers."""
        if self.process is None:
            exe = {
                "flag_embedding": ".venv-bge/bin/python",
                "sentence_transformers_multivector": ".venv-vago/bin/python",
                "local": sys.executable,
            }[self.settings.provider]
            self.process = await asyncio.create_subprocess_exec(
                exe,
                "-m",
                "retrieval_engine.bootstrap.worker",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                limit=64 * 1024**2,
            )
            assert self.process.stdin
            self.process.stdin.write(self.settings.model_dump_json().encode() + b"\n")
        p = self.process
        assert p.stdin and p.stdout
        p.stdin.write(json.dumps(dict(texts=texts, query=query)).encode() + b"\n")
        await p.stdin.drain()
        rows = json.loads(await p.stdout.readline())
        if isinstance(rows, dict) and rows.get("error") == "token_limit_exceeded":
            raise ValueError("token_limit_exceeded")
        if not isinstance(rows, list) or len(rows) != len(texts):
            raise EmbeddingError("invalid_response")
        for row in rows:
            if set(row) != set(self.settings.representations):
                raise EmbeddingError("missing_representation")
            if "sparse" in row:
                row["sparse"] = {int(k): v for k, v in row["sparse"].items()}
        return rows

    async def encode(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Serialize small batches and discard the worker after a failed exchange."""
        async with self.lock:
            try:
                rows = []
                for i in range(0, len(texts), 4):
                    rows.extend(
                        await asyncio.wait_for(
                            self.exchange(texts[i : i + 4], query), 300
                        )
                    )
                return rows
            except BaseException as exc:
                await self.close()
                if isinstance(exc, Exception) and str(exc) != "token_limit_exceeded":
                    raise EmbeddingError("worker_unavailable") from exc
                raise


class CompositeEncoder:
    """Coordinate one worker per embedding model for mixed retrieval."""

    def __init__(self, settings: Composite) -> None:
        """Resolve shared execution settings and combine worker specifications."""
        self.workers = [ModelProcess(c) for c in settings.resolved]
        self.specification = CompositeSpec(
            tuple(specification(c) for c in settings.resolved)
        )

    async def encode(self, texts: list[str], *, query: bool) -> list[dict[str, Vector]]:
        """Merge concurrent worker outputs by input position and representation."""
        batches = await asyncio.gather(
            *(w.encode(texts, query) for w in self.workers), return_exceptions=True
        )
        for batch in batches:
            if isinstance(batch, BaseException):
                raise batch
        return [
            {k: v for row in rows for k, v in row.items()}
            for rows in zip(*batches, strict=True)
        ]

    async def close(self) -> None:
        """Shut down every model worker."""
        await asyncio.gather(*(w.close() for w in self.workers))
