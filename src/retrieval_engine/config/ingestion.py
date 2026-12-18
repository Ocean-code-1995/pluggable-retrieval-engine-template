"""Configure the transition from source records to indexed passages."""

from typing import Literal

from pydantic import Field

from .base import Section


class Ingestion(Section):
    """Control document splitting, batch size, deduplication and rebuild input."""

    splitter: Literal["paragraphs", "whole"] = "paragraphs"
    batch_size: int = Field(64, ge=1, le=500)
    deduplication: bool = True
    rebuild_file: str | None = None
