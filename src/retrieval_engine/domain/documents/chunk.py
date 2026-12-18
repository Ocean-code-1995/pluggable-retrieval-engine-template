"""Define stable identities for ingestion, retrieval and citations."""

import json
from dataclasses import dataclass
from hashlib import sha256
from typing import Any, cast


def digest(value: object) -> str:
    """Hash canonical JSON so mapping order cannot change an identifier."""
    return sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


@dataclass(frozen=True)
class Chunk:
    """Represent one searchable passage and its source-specific metadata."""

    id: str
    document_id: str
    content: str
    source: dict[str, Any]
    metadata: dict[str, Any]

    @property
    def namespace(self) -> str:
        """Return the connector that scopes this passage identifier."""
        return cast(str, self.source["connector"])

    @property
    def key(self) -> str:
        """Derive the storage key from the connector and passage identifier."""
        return digest([self.namespace, self.id])[:32]

    @property
    def content_hash(self) -> str:
        """Fingerprint the text independently of source metadata."""
        return digest(self.content)

    @property
    def citation(self) -> str:
        """Bind a citation to this exact passage, provenance and metadata."""
        return digest(
            [self.key, self.document_id, self.content, self.source, self.metadata]
        )
