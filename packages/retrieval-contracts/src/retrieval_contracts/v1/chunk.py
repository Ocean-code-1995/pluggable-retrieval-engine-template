"""Define the ingestion boundary for preprocessed passages."""

from pydantic import Field

from .base import Key, Text, Versioned
from .metadata import ChunkMetadataV1
from .source import SourceV1


class ChunkV1(Versioned):
    """Carry a prepared passage with its document identity, provenance and position."""

    id: Key | None = None
    document_id: Key
    page_content: Text
    source: SourceV1
    metadata: ChunkMetadataV1 = Field(default_factory=ChunkMetadataV1)
