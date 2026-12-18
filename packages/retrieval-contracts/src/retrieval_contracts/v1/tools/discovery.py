"""Describe the source catalog exposed by knowledge discovery."""

from ..base import Key, Strict


class SourceInfoV1(Strict):
    """Describe a connector visible to the requesting agent."""

    source_id: Key
    label: str
