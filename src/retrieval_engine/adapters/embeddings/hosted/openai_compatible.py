from ..remote.client import RemoteClient


class HostedClient(RemoteClient):
    def __init__(self, s, transport=None):
        import tiktoken

        self.tokenizer = tiktoken.get_encoding(s.tokenizer)
        super().__init__(s, transport)

    async def encode(self, texts, query):
        s = self.settings
        if any(len(self.tokenizer.encode_ordinary(x)) > s.max_tokens for x in texts):
            raise ValueError("token_limit_exceeded")
        r = await self.request(
            "embeddings", {"model": s.model, "input": texts, "encoding_format": "float"}
        )
        if r["model"] != s.model:
            raise ValueError("model_mismatch")
        data = sorted(r["data"], key=lambda x: x["index"])
        if [x["index"] for x in data] != list(range(len(texts))):
            raise ValueError("incomplete_response")
        return [{"dense": x["embedding"]} for x in data]
