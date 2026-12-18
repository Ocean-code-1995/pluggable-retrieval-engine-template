"""Exercise the API and shared agent handlers in process with a disposable index."""

import argparse
import asyncio
import json
from itertools import batched
from pathlib import Path
from typing import Any

import httpx
from retrieval_contracts.v1.retrieval import RetrievalResultV1
from retrieval_contracts.v1.tools.evidence import AgentSearchResultV1

from evaluation.datasets import read_dataset, resolve
from retrieval_engine import RetrievalEngine
from retrieval_engine.api.app import create_app
from retrieval_engine.sdk import AsyncRetrievalClient
from retrieval_engine.tools import KnowledgeTools


async def demo(
    root: Path, profile: str | Path, query: str | None = None
) -> tuple[str, RetrievalResultV1, AgentSearchResultV1]:
    """Ingest the reference dataset and compare SDK results with agent evidence."""
    _, chunks, questions, _ = read_dataset(root)
    if query is None:
        query = questions[0].query
    app = create_app(
        lambda: RetrievalEngine.from_config(
            profile, overrides={"index": {"provider": "memory"}}
        )
    )
    async with (
        app.router.lifespan_context(app),
        AsyncRetrievalClient(transport=httpx.ASGITransport(app=app)) as client,
    ):
        for batch in batched(chunks, 100):
            await client.ingest(list(batch))
        result = await client.retrieve(query, top_k=1)
        evidence = await KnowledgeTools(client).search_knowledge(query=query, top_k=1)
        return query, result, evidence


def snapshots(
    result: RetrievalResultV1, evidence: AgentSearchResultV1
) -> dict[str, dict[str, Any]]:
    """Normalize request IDs for reproducible reference snapshots."""
    ranked = result.model_dump(exclude_none=True)
    agent = evidence.model_dump(mode="json")
    ranked["request_id"] = "example-request"
    agent["meta"]["request_id"] = "example-tool-call"
    return {"retrieval_results.json": ranked, "agent_evidence.json": agent}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset")
    parser.add_argument("profile")
    parser.add_argument("--query")
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    root = resolve(args.dataset)
    question, result, evidence = asyncio.run(demo(root, args.profile, args.query))
    print(question)
    print(result.model_dump_json(indent=2, exclude_none=True))
    print(evidence.model_dump_json(indent=2))
    if args.save:
        (root / "expected").mkdir(exist_ok=True)
        for name, value in snapshots(result, evidence).items():
            (root / "expected" / name).write_text(
                json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
