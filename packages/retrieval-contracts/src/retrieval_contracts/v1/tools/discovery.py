from ..base import Key, Strict


class SourceInfoV1(Strict):
    source_id: Key
    label: str
