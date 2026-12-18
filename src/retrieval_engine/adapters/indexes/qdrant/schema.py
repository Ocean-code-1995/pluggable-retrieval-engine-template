"""Translate embedding specifications into Qdrant collection parameters."""

from dataclasses import asdict
from typing import TypedDict

from qdrant_client import models as m

from ....domain.documents.chunk import digest
from ....domain.embeddings.specification import (
    CompositeSpec,
    EmbeddingSpec,
)


class CollectionSchema(TypedDict):
    """Group Qdrant collection parameters and the embedding fingerprint."""

    vectors_config: dict[str, m.VectorParams]
    sparse_vectors_config: dict[str, m.SparseVectorParams]
    metadata: dict[str, str]


def schema(spec: EmbeddingSpec | CompositeSpec) -> CollectionSchema:
    """Build named vector settings and fingerprint the active embedding space."""
    dense = {}
    sparse = {}
    for mode in spec.representations:
        if mode == "sparse":
            sparse[mode] = m.SparseVectorParams()
        else:
            comparator = (
                m.MultiVectorConfig(comparator=m.MultiVectorComparator.MAX_SIM)
                if mode == "multivector"
                else None
            )
            dense[mode] = m.VectorParams(
                size=spec.dimension_for(mode),
                distance=m.Distance.COSINE,
                multivector_config=comparator,
            )
    return dict(
        vectors_config=dense,
        sparse_vectors_config=sparse,
        metadata={
            "fingerprint": digest(
                {
                    "embedding": asdict(spec),
                    "schema": 1,
                    "distance": "cosine",
                    "chunking": "prepared-or-paragraph-v1",
                }
            )
        },
    )
