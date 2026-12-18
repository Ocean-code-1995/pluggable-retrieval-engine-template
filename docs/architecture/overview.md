# Retrieval engine architecture

## Dependency rules

[System diagram](../../README.md#architecture) · [Design decisions](../decisions/README.md) · [Executable import rules](../../tests/architecture/test_imports.py)

| Layer | Responsibility and dependencies |
|---|---|
| `packages/retrieval-contracts` | Publish Pydantic wire types and schemas independently of the engine. |
| `domain` | Define Python records, scoring and identity using the standard library. |
| `ports` | Describe the domain operations a provider must implement through structural protocols. |
| `application` and `strategies` | Use domain records and ports. Keep orchestration separate from scoring, splitting and fusion policies. |
| `adapters` | Translate external formats and implement storage and encoder ports. Keep provider imports local to the relevant adapter. Reference configuration types under `TYPE_CHECKING` only. Bootstrap supplies validated settings at runtime. |
| `config` and `bootstrap` | Validate settings at startup, select dependencies and own their lifetimes. |
| `api` and `cli` | Validate incoming requests and call application services. HTTP access checks belong at the API boundary. |
| `sdk`, `tools` and MCP | Use wire contracts for HTTP clients and agent evidence. Keep agent transport and authentication out of the retrieval algorithms. |

Dependencies must be acyclic. For a new source, map its records into the shared contracts. For a model, implement an encoder adapter and declare its representations. For a ranking policy, implement [RankFusion](../../src/retrieval_engine/ports/retrieval/fusion.py) and wire it in the [retrieval builder](../../src/retrieval_engine/bootstrap/retrieval.py).

## Three-signal retrieval

![A query feeds BGE dense and sparse searches and VAGO MaxSim before a single rank fusion step](assets/overview/retrieval.png)

[Editable Excalidraw diagram](assets/overview/retrieval.excalidraw) · [Mixed profile](../../configurations/mixed.yaml) · [Fusion arithmetic](../theory/fusion/reciprocal-rank-fusion.md)

The example assumes a requested result count of 20 or fewer. Larger requests also raise the per-signal search depth. The same source scope and filters apply to all three searches.

## Retriever protocols and composition

The BGE-M3 hybrid profile uses `CombinedHybridRetriever` to encode a query once and search each configured representation. Mixed profiles encode once per model. The same rank fusion protocol combines the individual result lists. See [running profiles](../operations.md).

```mermaid
classDiagram
    class Retriever {
        <<Protocol>>
        +retrieve(query) RetrievalResult
    }

    class DenseRetriever
    class SparseRetriever
    class HybridRetriever
    class CombinedHybridRetriever
    class RankFusion {
        <<Protocol>>
    }
    class ColBERTRetriever
    class RerankingRetriever

    Retriever <|.. DenseRetriever
    Retriever <|.. SparseRetriever
    Retriever <|.. CombinedHybridRetriever
    CombinedHybridRetriever o-- RankFusion
    HybridRetriever o-- RankFusion
    Retriever <|.. HybridRetriever
    Retriever <|.. ColBERTRetriever
    Retriever <|.. RerankingRetriever

    HybridRetriever o-- DenseRetriever
    HybridRetriever o-- SparseRetriever
    RerankingRetriever o-- HybridRetriever
```

The dotted arrows show which classes satisfy the Python `Retriever` protocol. Each exposes `async def retrieve(self, query: RetrievalQuery) -> RetrievalResult`. Explicit inheritance is optional.

The open diamonds show one possible configuration. Here, `HybridRetriever` combines dense and sparse rankings, then `RerankingRetriever` reorders the combined results. Both accept any compatible retriever, so the same wrapper can also rerank ColBERT results directly.

## Agent access through MCP

The optional MCP server gives several agent applications one read-only interface. Each host first configures the server URL and authorization. Connected clients can discover their available tools. Public registry listing is unnecessary.

```mermaid
flowchart LR
    A[Agent client A] --> M[Shared MCP endpoint]
    B[Agent client B] --> M
    M --> T[Read-only knowledge tools]
    P[Python agent] --> T
    T --> S[Async retrieval SDK]
    S --> R[Retrieval API]
    R --> I[Authorized evidence]
```

1. Connect to the configured Streamable HTTP endpoint. Authorize each caller separately.
2. Discover the tool descriptions and schemas with `tools/list`.
3. Invoke a permitted tool through `tools/call`. Treat returned passages as evidence. Handle empty results separately from authorization or service failures.

### MCP server design

Use the [MCP Cookbook](https://github.com/Ocean-code-1995/mcp-cookbook) as the reference for a shared FastMCP server. The examples demonstrate patterns. Test the chosen [official Python SDK](https://github.com/modelcontextprotocol/python-sdk) version against the intended clients before release.

| Cookbook implementation | Template decision |
|---|---|
| [Lab 02 — Streamable HTTP](https://github.com/Ocean-code-1995/mcp-cookbook/blob/HEAD/lab/src/mcp_lab/servers/streamable_http_server.py) | Default to a shared `/mcp` endpoint. Register capabilities separately from starting the transport. |
| [Lab 04 — Scoped authentication](https://github.com/Ocean-code-1995/mcp-cookbook/blob/HEAD/lab/src/mcp_lab/servers/auth_server.py) | Adopt stateless HTTP and operation scopes. Replace the static teaching verifier with production OAuth validation and caller-scoped downstream credentials. |
| [Lab 01 — stdio](https://github.com/Ocean-code-1995/mcp-cookbook/blob/HEAD/lab/src/mcp_lab/servers/stdio_server.py) | Let a local client launch a subprocess using the same registration function. |

```text
src/retrieval_engine/adapters/integrations/mcp/
├── server.py                  # Configure FastMCP and launch either transport
├── capabilities/
│   ├── registration.py        # Single registration function for both transports
│   └── tools.py               # Bind explicit handlers from retrieval_engine.tools
└── auth/
    ├── verifier.py            # Verify credentials
    └── context.py             # Resolve the current caller and access scope
```

Register handlers once per server. Resolve caller permissions and a scoped async SDK client per request. Never capture the first caller’s credentials in a shared handler. Keep conversation state with the agent and use durable references so another replica can resolve a citation. The gateway exposes tools only.

### Read-only tool catalog

Each tool has its own configuration switch. Discovery and execution both check caller permissions and backend capabilities.

| MCP tool | REST route used by the SDK | Purpose |
|---|---|---|
| `list_knowledge_sources` | `GET /v1/knowledge-sources` | Discover accessible knowledge bases |
| `search_knowledge` | `POST /v1/retrieve` | Rank passages for a text query |
| `search_by_metadata` | `POST /v1/search/metadata` | Match exact field values without embedding a query |
| `get_chunk` | `GET /v1/chunks/{id}` | Verify a cited passage |
| `get_neighboring_chunks` | `GET /v1/chunks/{id}/neighbors` | Expand context within the same revision |
| `get_document_metadata` | `GET /v1/documents/{id}/metadata` | Inspect permitted properties and provenance |
| `get_document_sections` | `GET /v1/documents/{id}/sections` | Browse visible headings and their passage references |

For example, an agent can list permitted manuals, filter by language, inspect a manual’s section outline and fetch the passage it wants to cite. If headings or document ordering are unavailable, it can still search and retrieve individual passages.

See the [agent guide](../agents.md), [wire contracts](../contracts/README.md) and official MCP specifications for [tools](https://modelcontextprotocol.io/specification/latest/server/tools), [transports](https://modelcontextprotocol.io/specification/latest/basic/transports) and [authorization](https://modelcontextprotocol.io/specification/latest/basic/authorization).
