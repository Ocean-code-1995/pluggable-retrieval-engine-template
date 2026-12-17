from ..adapters.indexes.memory import MemoryIndex
from ..adapters.indexes.partitioned import PartitionedIndex


async def single(settings, spec):
    if settings.provider == "memory":
        return MemoryIndex()
    from ..adapters.indexes.qdrant.client import QdrantIndex

    return await QdrantIndex.open(settings, spec)


async def build_index(settings, spec):
    s = settings.index
    if (
        settings.embedding.runtime != "composite"
        or settings.embedding.layout == "shared"
    ):
        return await single(s, spec)
    parts: list[tuple] = []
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
