from .base import Key, Strict, Text


class SourceV1(Strict):
    connector: Key
    external_id: Text
    uri: Text | None = None
    revision: Text | None = None
