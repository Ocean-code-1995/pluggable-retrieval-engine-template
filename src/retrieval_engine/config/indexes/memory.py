"""Identify the in-memory backend in the discriminated index configuration."""

from typing import Literal

from ..base import Section


class Memory(Section):
    """Select the process-local vector index for an ephemeral corpus."""

    provider: Literal["memory"] = "memory"
