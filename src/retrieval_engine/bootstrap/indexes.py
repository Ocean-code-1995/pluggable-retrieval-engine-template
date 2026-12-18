"""Select index lifetimes and representation routing at engine startup."""

from ..adapters.indexes.memory import MemoryIndex
from ..adapters.indexes.partitioned import PartitionedIndex
from ..config.indexes.memory import Memory
from ..config.indexes.qdrant import Qdrant
from ..config.settings import EngineSettings
from ..domain.embeddings.specification import (
    CompositeSpec,
    EmbeddingSpec,
)
from ..ports.storage.index import SearchIndex


async def single(
    settings: Memory | Qdrant, spec: EmbeddingSpec | CompositeSpec
) -> SearchIndex:
    """Open one configured backend for the supplied vector space."""
    if settings.provider == "memory":
        return MemoryIndex()
    from ..adapters.indexes.qdrant.client import QdrantIndex

    return await QdrantIndex.open(settings, spec)


async def build_index(
    settings: EngineSettings, spec: EmbeddingSpec | CompositeSpec
) -> SearchIndex:
    """Assemble shared or per-model storage and validate partition consistency."""
    s = settings.index
    if (
        settings.embedding.runtime != "composite"
        or settings.embedding.layout == "shared"
    ):
        return await single(s, spec)
    assert isinstance(spec, CompositeSpec)
    parts: list[tuple[tuple[str, ...], SearchIndex]] = []
    try:
        for component in spec.components:
            target = s
            if s.provider == "qdrant":
                suffix = "__" + "_".join(component.representations)
                target = s.model_copy(
                    update={
                        "collection": s.collection + suffix,
                        "path": s.path + suffix if s.path else None,
                    }
                )
            parts.append((component.representations, await single(target, component)))
        index = PartitionedIndex(parts)
        await index.scan()
        return index
    except BaseException:
        await PartitionedIndex(parts).close()
        raise
