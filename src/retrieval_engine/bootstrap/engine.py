"""Assemble the retrieval application and own its asynchronous lifetime."""

from pathlib import Path
from typing import Self, Unpack

from ..application.ingestion.ingest_chunks import Ingest
from ..config.loading import LoadOptions, load_engine_settings
from ..config.settings import EngineSettings
from ..domain.retrieval.query import RetrievalQuery
from ..domain.retrieval.result import RetrievalResult
from ..observability.metrics import Metrics
from ..strategies.chunking.paragraphs import paragraphs, whole
from .embeddings import build_encoder
from .indexes import build_index
from .retrieval import build_retrieval


class RetrievalEngine:
    """Provide an in-process entry point for ingestion and scoped retrieval.

    Configuration is validated before startup. Enter the async context to
    open inference and storage resources and exit it to release both.

    Examples:
        >>> engine = RetrievalEngine.from_config()
        >>> engine.settings.index.provider
        'memory'
    """

    def __init__(self, settings: EngineSettings) -> None:
        """Select document splitting and initialize per-engine telemetry."""
        self.settings = settings
        self.metrics = Metrics()
        self.splitter = (
            paragraphs if settings.ingestion.splitter == "paragraphs" else whole
        )

    @classmethod
    def from_config(
        cls, path: str | Path | None = None, **kwargs: Unpack[LoadOptions]
    ) -> Self:
        """Validate configuration sources before constructing an engine."""
        return cls(load_engine_settings(path, **kwargs))

    async def __aenter__(self) -> Self:
        """Open dependencies in order and clean up partially initialized resources."""
        s = self.settings
        self.encoder = build_encoder(s.embedding)
        try:
            self.index = await build_index(s, self.encoder.specification)
            self.search = build_retrieval(s.search, self.encoder, self.index)
            self.ingestion = Ingest(
                self.index,
                self.encoder,
                s.ingestion.batch_size,
                s.ingestion.deduplication,
            )
            return self
        except BaseException:
            try:
                if hasattr(self, "index"):
                    await self.index.close()
            finally:
                await self.encoder.close()
            raise

    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult:
        """Execute a search while tracking latency, errors and empty results."""
        with self.metrics.stage("retrieval"):
            result = await self.search.execute(query)
            if not result.hits:
                self.metrics.counts["empty_results"] += 1
            return result

    async def __aexit__(self, *args: object) -> None:
        """Close storage and inference resources even if storage cleanup fails."""
        try:
            await self.index.close()
        finally:
            await self.encoder.close()
