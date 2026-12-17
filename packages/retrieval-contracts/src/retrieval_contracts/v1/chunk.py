from pydantic import Field

from .base import Key, Text, Versioned
from .metadata import ChunkMetadataV1
from .source import SourceV1


class ChunkV1(Versioned):
    id: Key | None = None
    document_id: Key
    page_content: Text
    source: SourceV1
    metadata: ChunkMetadataV1 = Field(default_factory=ChunkMetadataV1)
