import asyncio

from retrieval_engine.sdk import AsyncRetrievalClient
from retrieval_engine.tools import KnowledgeTools


async def main():
    async with AsyncRetrievalClient() as client:
        evidence = await KnowledgeTools(client).search_knowledge(query="library hours")
        print(evidence.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
