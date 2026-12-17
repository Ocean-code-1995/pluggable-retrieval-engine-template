# Design decisions

Use structural protocols to keep retrieval, encoding and storage independently replaceable. The bootstrap layer selects implementations. Combined hybrid search shares a single model call. Generic hybrid composition and reranking accept separate strategies. A source connector translates into the versioned contracts before domain conversion.

Keep wire validation independent from runtime settings and provider dependencies. The engine executes trusted local calls. The API owns caller authorization. The SDK and stateless MCP gateway share contract models. Only providers with atomic conditional revision checks can advertise whole-document replacement.

Use separate environments for conflicting ML dependencies. Model-specific formats stay behind encoder adapters. Vector compatibility is enforced through index fingerprints. See the [architecture](../architecture/overview.md).
