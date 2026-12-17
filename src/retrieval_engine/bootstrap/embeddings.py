import asyncio
import math

from ..ports.embeddings.errors import EmbeddingError
from .specification import specification


def unit(vector, size):
    v = list(map(float, vector))
    norm = math.hypot(*v)
    if len(v) != size or not norm or not math.isfinite(norm):
        raise ValueError("invalid_embedding")
    return [x / norm for x in v]


class CheckedEncoder:
    def __init__(self, s, provider):
        self.provider = provider
        self.settings = s
        self.lock = asyncio.Semaphore(1 if s.runtime == "embedded" else 4)
        self.specification = specification(s)

    async def encode(self, texts, *, query):
        s = self.settings
        result = []
        async with self.lock:
            for i in range(0, len(texts), s.batch_size):
                batch = texts[i : i + s.batch_size]
                try:
                    rows = (
                        await asyncio.to_thread(self.provider.run, batch, query)
                        if s.runtime == "embedded"
                        else await self.provider.encode(batch, query)
                    )
                    if len(rows) != len(batch):
                        raise ValueError("incomplete_response")
                    for row in rows:
                        if set(row) != set(s.representations):
                            raise ValueError("missing_representation")
                        if "dense" in row:
                            row["dense"] = unit(row["dense"], s.dimension)
                        if "sparse" in row:
                            row["sparse"] = {
                                int(k): float(v) for k, v in row["sparse"].items()
                            }
                            if any(
                                not math.isfinite(v) for v in row["sparse"].values()
                            ):
                                raise ValueError("invalid_embedding")
                        if "multivector" in row:
                            row["multivector"] = [
                                unit(v, s.dimension) for v in row["multivector"]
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

    async def close(self):
        if self.settings.runtime != "embedded":
            await self.provider.close()


def build_encoder(s):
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
