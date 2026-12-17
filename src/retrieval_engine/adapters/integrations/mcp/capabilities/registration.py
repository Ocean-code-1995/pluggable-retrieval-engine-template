from contextlib import asynccontextmanager

from .....sdk import AsyncRetrievalClient
from .....tools import KnowledgeTools
from ..auth.context import credentials


@asynccontextmanager
async def registered_tools(settings):
    token, allowed = credentials(settings)
    async with AsyncRetrievalClient(
        str(settings.upstream.base_url), token=token, timeout=settings.upstream.timeout
    ) as client:
        yield KnowledgeTools(client, allowed, settings.budget)
