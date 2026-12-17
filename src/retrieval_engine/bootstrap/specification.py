from ..domain.embeddings.specification import EmbeddingSpec


def specification(s):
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
