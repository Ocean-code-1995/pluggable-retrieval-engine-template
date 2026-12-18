"""Derive a stable description of each configured embedding space."""

from ..config.embeddings.embedded import Embedded
from ..config.embeddings.hosted import Hosted
from ..config.embeddings.remote import Remote
from ..domain.embeddings.specification import EmbeddingSpec


def specification(s: Embedded | Hosted | Remote) -> EmbeddingSpec:
    """Capture model and encoding properties used to identify an index."""
    return EmbeddingSpec(
        s.model,
        s.revision,
        s.dimension,
        tuple(sorted(s.representations)),
        s.max_tokens,
        getattr(s, "tokenizer", None) or s.model,
        getattr(s, "precision", "server"),
        s.provider,
    )
