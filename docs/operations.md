# Configuration and operations

Each process loads one immutable Pydantic settings root at startup. Restart to pick up changes. Use `RETRIEVAL__` for the engine and `MCP__` for the gateway. Values resolve per field from explicit overrides, process environment, mounted files under /run/secrets, an explicitly selected --env-file, the YAML profile, then defaults. A mounted file uses the complete variable name, for example `RETRIEVAL__EMBEDDING__API_KEY`. Paths are relative to the process working directory. Selectors such as runtime and provider replace the old variant. Lists replace as a unit. Keep credentials out of profiles.

## Storage

For local persistence with no server use configurations/disk.yaml in both commands below. This profile uses storage/qdrant and allows one process at a time.

For a shared service start a private Qdrant instance reachable on localhost:6333. Then run the commands below. Each command opens the same collection alias.

```sh
uv sync --locked --extra local --extra qdrant
uv run --no-sync retrieval-engine --profile configurations/qdrant.yaml ingest examples/data/chunks.jsonl
uv run --no-sync retrieval-engine --profile configurations/qdrant.yaml search 'library hours'
```

For Docker, set RETRIEVAL__API__GRANTS as described in the [agent guide](agents.md) and run `make up`. Use `make up-mcp` to include the authenticated gateway, `make ps` to inspect services, `make logs` to follow logs and `make down` to stop without deleting volumes. Set a distinct COMPOSE_PROJECT_NAME per checkout when running multiple projects. Use a write grant to load data through HTTP. The named volume persists the index. The default container has no neural model weights. Protect Qdrant on a private network. Use TLS and secret injection for remote deployments.

## Embeddings

Use `make setup EMBEDDING=<extra>` to install any compatible optional embedding extra from pyproject.toml in its own .venv-<extra> directory. The default .venv remains independent. No activation is needed.

```sh
make setup EMBEDDING=bge
make setup EMBEDDING=vago
make check-model PROFILE=configurations/bge.yaml
make benchmark PROFILE=configurations/bge.yaml
```

An explicit EMBEDDING selects the environment and supplies the default profile filename. Otherwise Make selects an installed environment matching the profile filename stem, falling back to .venv. Run setup with the extra before using a local neural model. For a differently named profile, pass both arguments, for example `make serve EMBEDDING=bge PROFILE=configurations/custom.yaml`. The YAML profile and environment variables still control the runtime. Serving the provided neural profiles requires a running Qdrant server. The checks above use local ephemeral storage.

* Local hashing is for development. Use `make setup EMBEDDING=bge` for the pinned BGE-M3 hybrid profile. Dense and sparse representations share one encoding pass. The first run downloads weights.
* Use `make setup EMBEDDING=vago` for the independent VAGO environment. Their Transformers ranges conflict. Review the pinned repository code, weights and license before enabling `RETRIEVAL__EMBEDDING__TRUST_REMOTE_CODE=true` for [VAGO](../configurations/vago.yaml). Its limits are 32 query and 512 document tokens including prefixes. Use float32. GPU performance and precision need independent verification.
* For either model run `make check-model` with the appropriate PROFILE. This uses Qdrant local mode. Use `make benchmark` with the same argument for the in-memory smoke evaluation.
* Install the hosted extra for HTTP support and tiktoken. The [remote](../configurations/remote.yaml) example posts to /v1/embeddings with model, revision, input, input_type, truncate=false and max_tokens. Require the service to reject overflow and return ordered vectors, model, revision and truncated=false. The [hosted](../configurations/hosted.yaml) example posts to embeddings below its base URL. Set the API key separately. Verify model identity, tokenizer, endpoint and vendor retention policy before sending text. Hosted revision is an operator-supplied fingerprint. Replace all placeholder settings before use. Both HTTP adapters currently serve dense vectors only.

Change the collection when changing the model, representation, tokenizer or preprocessing. Reprocess the full corpus, validate the candidate, then switch the profile. A fingerprint mismatch blocks startup. Keep the prior collection and configuration for rollback. Never point an incompatible encoder at an existing collection.

## Administration

Check /health/live and /health/ready. Request IDs appear in X-Request-ID. Application logs contain status and elapsed time. Do not log request bodies. Restrict access to metadata and documentation. Run a single writer. The write lock is process-local.

Set RETRIEVAL__API__ADMIN=true with a dedicated admin scope and wildcard source grant. Under /v1/admin/indexes/{id} use GET stats or POST dedup-preview. Review before POST dedup-apply. It removes equivalent records with different IDs and can invalidate citations. Back up first. For same-profile rebuilds configure RETRIEVAL__INGESTION__REBUILD_FILE with a complete prepared snapshot, POST rebuild and verify counts and queries. POST rollback swaps the active and previous targets. Keep old physical collections until verification and retention checks finish. Rebuilds and administrative scans materialize data in memory. Load-test before using large corpora.
