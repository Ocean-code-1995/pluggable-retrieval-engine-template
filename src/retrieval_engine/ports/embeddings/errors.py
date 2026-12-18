"""Signal a sanitized inference failure to the application."""


class EmbeddingError(RuntimeError):
    """Safe provider failure code. The underlying error stays internal."""
