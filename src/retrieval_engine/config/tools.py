"""Select agent capabilities and constrain evidence size at discovery time."""

from typing import Literal

from pydantic import Field

from .base import Root


class ToolSettings(Root):
    """Control tool exposure and the maximum evidence budget."""

    tools: dict[
        Literal[
            "list_knowledge_sources",
            "search_knowledge",
            "search_by_metadata",
            "get_chunk",
            "get_neighboring_chunks",
            "get_document_metadata",
            "get_document_sections",
        ],
        bool,
    ] = {}
    budget: int = Field(3000, ge=256)
