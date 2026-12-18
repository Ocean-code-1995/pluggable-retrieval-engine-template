"""Validate the benchmark matrix before any model process starts."""

from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, PositiveFloat, model_validator


class Strict(BaseModel):
    """Reject unknown experiment settings before launching costly workers."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Experiment(Strict):
    """Select the signals and weights contributing to one benchmark ranking."""

    name: str = Field(pattern="^[a-zA-Z0-9_-]+$")
    sources: tuple[
        Literal[
            "bge.dense", "bge.sparse", "bge.multivector", "vago.multivector", "bm25"
        ],
        ...,
    ] = Field(min_length=1)
    weights: tuple[PositiveFloat, ...] = ()

    @model_validator(mode="after")
    def validate_sources(self) -> Self:
        """Reject invalid source selections and inconsistent fusion weights."""
        if len(set(self.sources)) != len(self.sources) or (
            self.weights and len(self.weights) != len(self.sources)
        ):
            raise ValueError("Require unique rankings with matching weights")
        return self


class Suite(Strict):
    """Group experiments with common candidate depth and fusion settings."""

    depth: int = Field(20, ge=10, le=1000)
    constant: int = Field(60, ge=1)
    experiments: list[Experiment] = Field(min_length=1)

    @model_validator(mode="after")
    def unique(self) -> Self:
        """Ensure experiment names are unique in generated reports."""
        if len(set(e.name for e in self.experiments)) != len(self.experiments):
            raise ValueError("Duplicate experiment")
        return self


def load(name: str) -> Suite:
    """Resolve and validate a named experiment specification."""
    if not name.isidentifier():
        raise ValueError("Invalid suite name")
    return Suite.model_validate(
        yaml.safe_load((Path("evaluation/suites") / (name + ".yaml")).read_text())
    )
