"""Describe provenance shared by documents and passages."""

from .base import Key, Strict, Text


class SourceV1(Strict):
    """Bind content to a connector namespace and external source identity."""

    connector: Key
    external_id: Text
    uri: Text | None = None
    revision: Text | None = None
