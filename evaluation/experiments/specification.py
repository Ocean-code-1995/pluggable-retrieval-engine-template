from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, PositiveFloat, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Experiment(Strict):
    name: str = Field(pattern="^[a-zA-Z0-9_-]+$")
    sources: tuple[
        Literal[
            "bge.dense", "bge.sparse", "bge.multivector", "vago.multivector", "bm25"
        ],
        ...,
    ] = Field(min_length=1)
    weights: tuple[PositiveFloat, ...] = ()

    @model_validator(mode="after")
    def validate_sources(self):
        if len(set(self.sources)) != len(self.sources) or (
            self.weights and len(self.weights) != len(self.sources)
        ):
            raise ValueError("Require unique rankings with matching weights")
        return self


class Suite(Strict):
    depth: int = Field(20, ge=10, le=1000)
    constant: int = Field(60, ge=1)
    experiments: list[Experiment] = Field(min_length=1)

    @model_validator(mode="after")
    def unique(self):
        if len(set(e.name for e in self.experiments)) != len(self.experiments):
            raise ValueError("Duplicate experiment")
        return self


def load(name):
    if not name.isidentifier():
        raise ValueError("Invalid suite name")
    return Suite.model_validate(
        yaml.safe_load((Path("evaluation/suites") / (name + ".yaml")).read_text())
    )
