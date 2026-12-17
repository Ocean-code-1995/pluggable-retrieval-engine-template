from ...domain.retrieval.result import RetrievalResult
from ...ports.retrieval.retriever import Retriever


class Retrieve:
    def __init__(self, strategy: Retriever, limit, fields, minimum):
        self.strategy = strategy
        self.limit = limit
        self.fields = fields
        self.minimum = minimum

    def validate(self, filters):
        if set(filters) - set(self.fields):
            raise ValueError("unsupported_filter")

    async def execute(self, q):
        self.validate(q.filters)
        if q.top_k > self.limit:
            raise ValueError("top_k_limit")
        result = await self.strategy.retrieve(q)
        return RetrievalResult(
            tuple(
                h
                for h in result.hits
                if self.minimum is None or h.score >= self.minimum
            )
        )
