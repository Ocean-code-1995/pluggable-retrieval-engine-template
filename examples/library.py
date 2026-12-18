"""Connect in-process retrieval to a minimal evidence consumer."""

import asyncio

from retrieval_engine import RetrievalEngine, RetrievalQuery
from retrieval_engine.adapters.sources.files import records
from retrieval_engine.domain.context.evidence import Context
from retrieval_engine.strategies.context.builder import build_context


def generate(context: Context) -> str:
    """Demonstrate a generator consuming assembled evidence with a fallback."""
    return context.text or "No supporting passage."


async def main() -> None:
    """Index synthetic passages and build a cited prompt for a local generator."""
    async with RetrievalEngine.from_config("configurations/local.yaml") as engine:
        await engine.ingestion.execute(list(records("examples/data/chunks.json")))
        result = await engine.retrieve(RetrievalQuery("library hours"))
        print(generate(build_context(result, 1000, markdown=True)))


if __name__ == "__main__":
    asyncio.run(main())
