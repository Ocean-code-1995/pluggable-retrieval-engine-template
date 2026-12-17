"""Expose only the configured capability of a combined provider."""

from dataclasses import dataclass

from ...ports.embeddings.combined import Encoder


@dataclass
class View:
    encoder: Encoder

    @property
    def specification(self):
        return self.encoder.specification

    async def select(self, name, texts, query):
        if name not in self.specification.representations:
            raise ValueError("unsupported_mode")
        return [r[name] for r in await self.encoder.encode(texts, query=query)]


class Dense(View):
    async def encode_dense_query(self, text):
        return (await self.select("dense", [text], True))[0]

    async def encode_dense_documents(self, texts):
        return await self.select("dense", texts, False)


class Sparse(View):
    async def encode_sparse_query(self, text):
        return (await self.select("sparse", [text], True))[0]

    async def encode_sparse_documents(self, texts):
        return await self.select("sparse", texts, False)


class Multi(View):
    async def encode_multivector_query(self, text):
        return (await self.select("multivector", [text], True))[0]

    async def encode_multivector_documents(self, texts):
        return await self.select("multivector", texts, False)
