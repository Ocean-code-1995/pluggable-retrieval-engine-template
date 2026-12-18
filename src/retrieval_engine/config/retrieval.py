"""Declare ranking and filtering policy independently of retrieval execution."""

from typing import Literal

from pydantic import Field, PositiveFloat

from .base import Section


class Search(Section):
    """Bound candidate selection, fusion weights, filters and final result counts."""

    strategy: Literal["dense", "sparse", "colbert", "hybrid"] = "dense"
    fusion: Literal["reciprocal_rank", "weighted_reciprocal_rank"] = "reciprocal_rank"
    weights: dict[str, PositiveFloat] = Field(default_factory=dict)
    rank_constant: int = Field(60, ge=1)
    candidate_depth: int = Field(0, ge=0, le=1000)
    default_top_k: int = Field(5, ge=1)
    max_top_k: int = Field(100, ge=1, le=100)
    min_score: float | None = None
    filter_fields: tuple[str, ...] = (
        "language",
        "category",
        "title",
        "document",
        "section_number",
    )
