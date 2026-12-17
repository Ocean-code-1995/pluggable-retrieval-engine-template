import json
from dataclasses import dataclass
from hashlib import sha256
from typing import Any


def digest(value) -> str:
    return sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


@dataclass(frozen=True)
class Chunk:
    id: str
    document_id: str
    content: str
    source: dict[str, Any]
    metadata: dict[str, Any]

    @property
    def namespace(self) -> str:
        return self.source["connector"]

    @property
    def key(self) -> str:
        return digest([self.namespace, self.id])[:32]

    @property
    def content_hash(self) -> str:
        return digest(self.content)

    @property
    def citation(self) -> str:
        return digest(
            [self.key, self.document_id, self.content, self.source, self.metadata]
        )
