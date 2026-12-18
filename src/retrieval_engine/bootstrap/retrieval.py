"""Assemble the configured ranking policy from encoder and storage ports."""

from ..adapters.embeddings.views import Dense, Multi, Sparse
from ..application.retrieval.retrieve import Retrieve
from ..config.retrieval import Search
from ..ports.embeddings.combined import Encoder
from ..ports.retrieval.retriever import Retriever
from ..ports.storage.index import VectorSearch
from ..strategies.fusion.reciprocal_rank import ReciprocalRank
from ..strategies.retrieval.hybrid import CombinedHybridRetriever
from ..strategies.retrieval.vector import (
    ColBERTRetriever,
    DenseRetriever,
    SparseRetriever,
)


def build_retrieval(search: Search, encoder: Encoder, index: VectorSearch) -> Retrieve:
    """Compose the selected retrieval strategy with application query limits."""
    selected: Retriever
    match search.strategy:
        case "dense":
            selected = DenseRetriever(Dense(encoder), index)
        case "sparse":
            selected = SparseRetriever(Sparse(encoder), index)
        case "colbert":
            selected = ColBERTRetriever(Multi(encoder), index)
        case "hybrid":
            weights = (
                tuple(search.weights[m] for m in encoder.specification.representations)
                if search.weights
                else ()
            )
            selected = CombinedHybridRetriever(
                encoder,
                index,
                ReciprocalRank(weights, search.rank_constant),
                search.candidate_depth,
            )
        case _:
            raise ValueError("unsupported_strategy")
    return Retrieve(selected, search.max_top_k, search.filter_fields, search.min_score)
