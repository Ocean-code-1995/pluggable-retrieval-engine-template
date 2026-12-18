"""Select inference providers and enforce the shared embedding contract."""

import asyncio
import math
from collections.abc import Iterable
from typing import Protocol, cast

from ..config.embeddings.composite import Composite
from ..config.embeddings.embedded import Embedded
from ..config.embeddings.hosted import Hosted
from ..config.embeddings.remote import Remote
from ..domain.embeddings.specification import (
    DenseVector,
    MultiVector,
    SparseVector,
    Vector,
)
from ..ports.embeddings.combined import Encoder
from ..ports.embeddings.errors import EmbeddingError
from .specification import specification


class EmbeddedProvider(Protocol):
    """Supply synchronous inference for a worker thread."""

    def run(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Return one representation map per text."""
        ...


class NetworkProvider(Protocol):
    """Provide asynchronous inference and connection cleanup."""

    async def encode(self, texts: list[str], query: bool) -> list[dict[str, Vector]]:
        """Fetch representations in request order."""
        ...

    async def close(self) -> None:
        """Release the underlying network session."""
        ...


type Provider = EmbeddedProvider | NetworkProvider


def unit(vector: Iterable[float], size: int) -> list[float]:
    """Normalize a finite, nonzero vector of the expected dimension."""
    v = list(map(float, vector))
    norm = math.hypot(*v)
    if len(v) != size or not norm or not math.isfinite(norm):
        raise ValueError("invalid_embedding")
    return [x / norm for x in v]


class CheckedEncoder:
    """Validate provider batches before indexing or retrieval can consume them."""

    def __init__(self, s: Embedded | Hosted | Remote, provider: Provider) -> None:
        """Bind the provider, concurrency limit and expected vector specification."""
        self.provider = provider
        self.settings = s
        self.lock = asyncio.Semaphore(1 if s.runtime == "embedded" else 4)
        self.specification = specification(s)

    async def encode(self, texts: list[str], *, query: bool) -> list[dict[str, Vector]]:
        """Batch inference, verify representation coverage and normalize vectors.

        Dense vectors and individual token vectors are normalized to unit
        length. Sparse weights retain their magnitudes. Documents and
        queries must follow the same representation and dimension rules.

        Raises:
            ValueError: If text exceeds provider input limits.
            EmbeddingError: If inference fails or returns malformed vectors.
        """
        s = self.settings
        result: list[dict[str, Vector]] = []
        async with self.lock:
            for i in range(0, len(texts), s.batch_size):
                batch = texts[i : i + s.batch_size]
                try:
                    rows = (
                        await asyncio.to_thread(
                            cast(EmbeddedProvider, self.provider).run, batch, query
                        )
                        if s.runtime == "embedded"
                        else await cast(NetworkProvider, self.provider).encode(
                            batch, query
                        )
                    )
                    if len(rows) != len(batch):
                        raise ValueError("incomplete_response")
                    for row in rows:
                        if set(row) != set(s.representations):
                            raise ValueError("missing_representation")
                        if "dense" in row:
                            row["dense"] = unit(
                                cast(DenseVector, row["dense"]), s.dimension
                            )
                        if "sparse" in row:
                            row["sparse"] = {
                                int(k): float(v)
                                for k, v in cast(SparseVector, row["sparse"]).items()
                            }
                            if any(
                                not math.isfinite(v)
                                for v in cast(SparseVector, row["sparse"]).values()
                            ):
                                raise ValueError("invalid_embedding")
                        if "multivector" in row:
                            row["multivector"] = [
                                unit(v, s.dimension)
                                for v in cast(MultiVector, row["multivector"])
                            ]
                            if not row["multivector"]:
                                raise ValueError("invalid_embedding")
                    result.extend(rows)
                except ValueError as exc:
                    if str(exc) in (
                        "token_limit_exceeded",
                        "invalid_token_count",
                        "input_too_large",
                    ):
                        raise
                    raise EmbeddingError("invalid_provider_response") from exc
                except Exception as exc:
                    raise EmbeddingError("embedding_unavailable") from exc
        return result

    async def close(self) -> None:
        """Release network resources for externally hosted inference."""
        if self.settings.runtime != "embedded":
            await cast(NetworkProvider, self.provider).close()


def build_encoder(s: Composite | Embedded | Remote | Hosted) -> Encoder:
    """Load only the configured inference adapter and wrap its output checks."""
    if s.runtime == "composite":
        from .composite import CompositeEncoder

        return CompositeEncoder(s)
    if s.runtime == "remote":
        from ..adapters.embeddings.remote.client import RemoteClient

        return CheckedEncoder(s, RemoteClient(s))
    elif s.runtime == "hosted":
        from ..adapters.embeddings.hosted.openai_compatible import HostedClient

        return CheckedEncoder(s, HostedClient(s))
    elif s.provider == "local":
        from ..adapters.embeddings.embedded.local import Local

        return CheckedEncoder(s, Local(s))
    elif s.provider == "flag_embedding":
        from ..adapters.embeddings.embedded.flag_embedding import BGE

        return CheckedEncoder(s, BGE(s))
    else:
        from ..adapters.embeddings.embedded.sentence_transformers_multivector import (
            Vago,
        )

        p = Vago(s)
    return CheckedEncoder(s, p)
