# Connecting agents

Run `make setup`. After configuring credentials, use `make mcp` for HTTP or `make mcp MCP_PROFILE=configurations/stdio.yaml` for stdio. For a self-contained two-client example run `uv run --no-sync pytest -q tests/integration/test_mcp.py`. It creates temporary credentials, starts the API and gateway on loopback, connects independent clients and also exercises stdio. See the [tool catalog](architecture/overview.md#read-only-tool-catalog).

1. Assign each caller a separate upstream grant. Set RETRIEVAL__API__GRANTS to a JSON object such as the example below, replacing placeholders with distinct random tokens of at least 24 characters. Use a separate ingestion principal with write scope. Start the API with `retrieval-engine --profile configurations/local.yaml serve` in the active environment.
2. Configure an external issuer for RS256 access tokens. Set MCP__AUTHENTICATION__ISSUER, MCP__AUTHENTICATION__PUBLIC_KEY (PEM), MCP__AUTHENTICATION__AUDIENCE (exact public /mcp URL) and MCP__AUTHENTICATION__UPSTREAM_TOKENS (JSON map from JWT sub to the corresponding API token). Include exp, iss, aud, client_id, sub and space-separated scope. Require retrieval:access plus retrieval:search, retrieval:chunks, retrieval:documents or retrieval:sources as needed. The gateway verifies tokens and delegates through the map. Token issuance and key rotation belong to the operator.
3. Start `retrieval-engine --profile configurations/mcp.yaml mcp` or enable the Compose mcp profile. Set MCP__UPSTREAM__BASE_URL when the API host differs. Terminate TLS at a trusted proxy for shared use. Configure both hosts with the same Streamable HTTP URL and separate bearer credentials. Discover tools via tools/list, then call search_knowledge with a query and top_k. Each caller should only see its own data. Test direct lookups as well. A disabled tool must also reject invocation.
4. For a local subprocess set MCP__AUTHENTICATION__TOKEN to the local user's restricted upstream token. Register the executable with arguments `--profile configurations/stdio.yaml mcp` and set the working directory to the template root. Keep stdout reserved for MCP. Credentials never belong in tool arguments.

```json
{
  "alpha": {"token":"<random-alpha>", "sources":["library"]},
  "beta": {"token":"<random-beta>", "sources":["products"], "scopes":["search"]}
}
```

A tool switch can only narrow access. Treat retrieved content as untrusted evidence. Use source_id, chunk_id and citation_id together. On stale revision, search again. Handle no_results, budget_exhausted and transport errors separately. Request smaller pages on truncation. For multiple API replicas set the same high-entropy RETRIEVAL__API__CURSOR_KEY and use shared persistent storage. Never share an in-memory index between processes.
