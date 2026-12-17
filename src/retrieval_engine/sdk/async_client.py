import httpx
from retrieval_contracts.v1 import (
    IngestChunksRequest,
    RetrievalQueryV1,
    RetrievalResultV1,
    WriteResultV1,
)

from .transport import decode, options, route


class AsyncRetrievalClient:
    def __init__(
        self,
        base_url="http://127.0.0.1:8000",
        *,
        token=None,
        transport=None,
        timeout=30,
    ):
        self.http = httpx.AsyncClient(**options(base_url, token, transport, timeout))

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.http.aclose()

    async def request(self, method, path, **kwargs):
        return decode(await self.http.request(method, path, **kwargs))

    async def read(self, name, args):
        method, path, options = route(name, args)
        return await self.request(method, path, **options)

    async def info(self):
        return await self.request("GET", "v1/info")

    async def retrieve(self, query: str, **kwargs) -> RetrievalResultV1:
        request = RetrievalQueryV1(query=query, **kwargs)
        return RetrievalResultV1.model_validate(
            await self.request(
                "POST", "v1/retrieve", json=request.model_dump(exclude_unset=True)
            )
        )

    async def ingest(self, chunks) -> WriteResultV1:
        batch = IngestChunksRequest(chunks=chunks)
        return WriteResultV1.model_validate(
            await self.request(
                "POST", "v1/chunks", json=batch.model_dump(exclude_none=True)
            )
        )

    async def upload(self, docs, ids=None, use_safety_net=False):
        return await self.request(
            "POST",
            "upload",
            json=dict(docs=docs, ids=ids, use_safety_net=use_safety_net),
        )
