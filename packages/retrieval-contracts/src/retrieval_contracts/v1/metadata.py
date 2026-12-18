"""Preserve source structure alongside searchable text."""

from pydantic import ConfigDict, Field, JsonValue, NonNegativeInt, PositiveInt

from .base import Strict, Text


class HeaderV1(Strict):
    """Identify a heading by its level and visible text."""

    level: PositiveInt
    text: Text


class ChunkMetadataV1(Strict):
    """Carry ordering, heading paths and producer-specific passage annotations."""

    model_config = ConfigDict(extra="allow")
    __pydantic_extra__: dict[str, JsonValue] = Field(init=False)
    document: Text | None = None
    title: Text | None = None
    language: Text | None = None
    section_number: NonNegativeInt | None = None
    chunk_index: NonNegativeInt | None = None
    page_number: PositiveInt | None = None
    n_tokens: NonNegativeInt | None = None
    header_hierarchy: list[HeaderV1] = Field(default_factory=list)
    text_body: str | None = None
    tokenizer: Text | None = None
    chunking_strategy: Text | None = None
    chunking_version: Text | None = None
