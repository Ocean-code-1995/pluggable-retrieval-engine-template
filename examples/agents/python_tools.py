"""Show how a Python agent obtains evidence without an MCP transport."""

import asyncio

from retrieval_engine.sdk import AsyncRetrievalClient
from retrieval_engine.tools import KnowledgeTools


async def main() -> None:
    """Demonstrate an agent search through the asynchronous SDK."""
    async with AsyncRetrievalClient() as client:
        evidence = await KnowledgeTools(client).search_knowledge(query="library hours")
        print(evidence.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
