import httpx
from retrieval_contracts.v1 import (
    IngestChunksRequest,
    RetrievalQueryV1,
    RetrievalResultV1,
    WriteResultV1,
)

from .transport import decode, options, route


class RetrievalClient:
    def __init__(
        self,
        base_url="http://127.0.0.1:8000",
        *,
        token=None,
        transport=None,
        timeout=30,
    ):
        self.http = httpx.Client(**options(base_url, token, transport, timeout))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.http.close()

    def request(self, method, path, **kwargs):
        return decode(self.http.request(method, path, **kwargs))

    def read(self, name, args):
        method, path, options = route(name, args)
        return self.request(method, path, **options)

    def info(self):
        return self.request("GET", "v1/info")

    def retrieve(self, query: str, **kwargs) -> RetrievalResultV1:
        request = RetrievalQueryV1(query=query, **kwargs)
        return RetrievalResultV1.model_validate(
            self.request(
                "POST", "v1/retrieve", json=request.model_dump(exclude_unset=True)
            )
        )

    def ingest(self, chunks) -> WriteResultV1:
        batch = IngestChunksRequest(chunks=chunks)
        return WriteResultV1.model_validate(
            self.request("POST", "v1/chunks", json=batch.model_dump(exclude_none=True))
        )

    def upload(self, docs, ids=None, use_safety_net=False):
        return self.request(
            "POST",
            "upload",
            json=dict(docs=docs, ids=ids, use_safety_net=use_safety_net),
        )
