from typing import Protocol

from ...domain.retrieval.query import RetrievalQuery
from ...domain.retrieval.result import RetrievalResult


class Retriever(Protocol):
    async def retrieve(self, query: RetrievalQuery) -> RetrievalResult: ...
