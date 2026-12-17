from typing import Protocol

from .definitions import TOOLS
from .evidence import project
from .permissions import permitted


class ReadOnlyClient(Protocol):
    async def read(self, name, args) -> dict: ...
    async def info(self) -> dict: ...


class KnowledgeTools:
    def __init__(self, client: ReadOnlyClient, enabled=None, budget=3000):
        self.client = client
        self.enabled = tuple(TOOLS) if enabled is None else enabled
        self.budget = budget

    async def available(self):
        info = await self.client.info()
        return permitted(info["scopes"], set(self.enabled) & set(info["tools"]))

    async def call(self, name, arguments):
        allowed = await self.available()
        if name not in allowed:
            raise PermissionError("unavailable")
        tool = allowed[name]
        params = tool.input.model_validate(arguments)
        data = await self.client.read(name, params)
        return project(tool, data, self.budget)

    async def search_knowledge(self, **kwargs):
        return await self.call("search_knowledge", kwargs)
