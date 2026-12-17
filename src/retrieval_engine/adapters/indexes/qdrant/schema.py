from dataclasses import asdict

from qdrant_client import models as m

from ....domain.documents.chunk import digest


def schema(spec):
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
