"""Define the ingestion boundary for unsplit text."""

from pydantic import Field

from .base import Key, Text, Versioned
from .metadata import ChunkMetadataV1
from .source import SourceV1


class DocumentV1(Versioned):
    """Supply document text and provenance for server-side chunking."""

    id: Key
    content: Text
    source: SourceV1
    metadata: ChunkMetadataV1 = Field(default_factory=ChunkMetadataV1)
