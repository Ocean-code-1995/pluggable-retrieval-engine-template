"""Describe local inference resources and the common model contract."""

from typing import Literal

from pydantic import PositiveInt

from ..base import Section


class Model(Section):
    """Specify model identity, vector dimensions and inference limits."""

    model: str = "local-hash"
    revision: str = "1"
    representations: tuple[Literal["dense", "sparse", "multivector"], ...] = ("dense",)
    batch_size: PositiveInt = 32
    max_tokens: PositiveInt = 512
    dimension: PositiveInt = 384


class Embedded(Model):
    """Select an in-process provider, precision and execution device."""

    runtime: Literal["embedded"] = "embedded"
    provider: Literal[
        "local", "flag_embedding", "sentence_transformers_multivector"
    ] = "local"
    device: str = "auto"
    precision: Literal["float32", "float16"] = "float32"
    trust_remote_code: bool = False
