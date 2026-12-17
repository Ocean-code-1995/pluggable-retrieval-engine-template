from ..application.ingestion.ingest_chunks import Ingest
from ..config.loading import load_engine_settings
from ..observability.metrics import Metrics
from ..strategies.chunking.paragraphs import paragraphs, whole
from .embeddings import build_encoder
from .indexes import build_index
from .retrieval import build_retrieval


class RetrievalEngine:
    def __init__(self, settings):
        self.settings = settings
        self.metrics = Metrics()
        self.splitter = (
            paragraphs if settings.ingestion.splitter == "paragraphs" else whole
        )

    @classmethod
    def from_config(cls, path=None, **kwargs):
        return cls(load_engine_settings(path, **kwargs))

    async def __aenter__(self):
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

    async def retrieve(self, query):
        with self.metrics.stage("retrieval"):
            result = await self.search.execute(query)
            if not result.hits:
                self.metrics.counts["empty_results"] += 1
            return result

    async def __aexit__(self, *args):
        try:
            await self.index.close()
        finally:
            await self.encoder.close()
