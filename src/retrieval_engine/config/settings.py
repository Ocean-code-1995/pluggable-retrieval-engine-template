"""Check cross-component invariants when assembling an engine profile."""

import math
from typing import Self

from pydantic import Field, model_validator

from .api import API
from .base import Root
from .embeddings.composite import Composite
from .embeddings.embedded import Embedded
from .embeddings.hosted import Hosted
from .embeddings.remote import Remote
from .indexes.memory import Memory
from .indexes.qdrant import Qdrant
from .ingestion import Ingestion
from .retrieval import Search


class EngineSettings(Root):
    """Validate index, embedding and retrieval compatibility before startup."""

    embedding: Composite | Embedded | Remote | Hosted = Field(
        default_factory=Embedded, discriminator="runtime"
    )
    index: Memory | Qdrant = Field(default_factory=Memory, discriminator="provider")
    search: Search = Search()
    ingestion: Ingestion = Ingestion()
    api: API = API()

    @model_validator(mode="after")
    def compatible(self) -> Self:
        """Reject unsupported provider combinations and inconsistent search limits."""
        e = self.embedding
        for component in e.resolved if isinstance(e, Composite) else (e,):
            check_model(component)
        if len(set(e.representations)) != len(e.representations):
            raise ValueError("Duplicate representation")
        if isinstance(e, Composite) and e.layout == "separate" and self.api.admin:
            raise ValueError("Separate indexes do not support administration")
        if self.index.provider == "qdrant":
            if self.index.path is not None and (
                not self.index.path.strip()
                or self.index.api_key
                or self.index.host != "localhost"
            ):
                raise ValueError("Conflicting local and remote Qdrant options")
            if self.index.comparator and "multivector" not in e.representations:
                raise ValueError("Comparator requires multivector")
        expected = {
            "dense": {"dense"},
            "colbert": {"multivector"},
            "sparse": {"sparse"},
            "hybrid": set(e.representations),
        }[self.search.strategy]
        if self.search.strategy == "hybrid" and len(expected) < 2:
            raise ValueError("Hybrid requires multiple representations")
        required = (
            expected if self.search.fusion == "weighted_reciprocal_rank" else set()
        )
        if (
            set(self.search.weights) != required
            or (required and self.search.strategy != "hybrid")
            or any(not math.isfinite(w) for w in self.search.weights.values())
        ):
            raise ValueError("Provide one finite weight per hybrid mode")
        if set(e.representations) != expected:
            raise ValueError("Incompatible representations or dimension")
        if self.search.default_top_k > self.search.max_top_k:
            raise ValueError("Invalid top-k range")
        if (
            self.api.cursor_key
            and len(self.api.cursor_key.get_secret_value().strip()) < 24
        ):
            raise ValueError("Invalid cursor key")
        if self.api.admin and not self.api.grants:
            raise ValueError("Admin requires explicit grants")
        tokens = [g.token.get_secret_value().strip() for g in self.api.grants.values()]
        if len(set(tokens)) != len(tokens) or any(len(t) < 24 for t in tokens):
            raise ValueError("Invalid grant credentials")
        return self


def check_model(e: Embedded | Remote | Hosted) -> None:
    """Check model-specific capabilities, precision and endpoint restrictions."""
    expected = set(e.representations)
    if not expected or not e.model.strip() or not e.revision.strip() or e.dimension < 1:
        raise ValueError("Invalid model settings")
    if e.provider == "local" and (
        e.precision != "float32" or expected != {"dense"} or e.model != "local-hash"
    ):
        raise ValueError("Local profile supports local-hash dense only")
    if e.provider == "sentence_transformers_multivector" and (
        expected != {"multivector"}
        or e.precision != "float32"
        or e.dimension != 128
        or e.max_tokens > 512
        or not e.trust_remote_code
    ):
        raise ValueError("Review multivector code and use float32")
    if e.provider == "flag_embedding" and (
        e.model == "local-hash"
        or (e.model == "BAAI/bge-m3" and e.dimension != 1024)
        or e.max_tokens > 8192
        or (e.device == "cpu" and e.precision == "float16")
    ):
        raise ValueError("Invalid BGE settings")
    if e.runtime != "embedded" and expected != {"dense"}:
        raise ValueError("Network adapters support dense only")
    if e.runtime != "embedded" and (
        e.endpoint.username
        or e.endpoint.password
        or e.endpoint.query
        or e.endpoint.fragment
    ):
        raise ValueError("Invalid endpoint")
