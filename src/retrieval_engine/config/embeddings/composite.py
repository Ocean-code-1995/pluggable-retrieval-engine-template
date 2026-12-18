"""Resolve component profiles for mixed-model inference."""

from typing import Literal

from pydantic import Field

from ..base import Section
from .embedded import Embedded


class Composite(Section):
    """Configure multiple embedded models and their shared or separate indexes."""

    runtime: Literal["composite"]
    layout: Literal["separate", "shared"] = "separate"
    components: tuple[Embedded, ...] = Field(min_length=2, max_length=3)
    trust_remote_code: bool = False
    device: str | None = None

    @property
    def resolved(self) -> tuple[Embedded, ...]:
        """Apply device and trust settings to each component before startup."""
        return tuple(
            c.model_copy(
                update={
                    "trust_remote_code": self.trust_remote_code,
                    "device": self.device or c.device,
                }
            )
            for c in self.components
        )

    @property
    def representations(self) -> tuple[str, ...]:
        """Flatten configured modes in component order."""
        return tuple(mode for c in self.components for mode in c.representations)
