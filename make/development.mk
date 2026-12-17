##@ Development
.PHONY: setup serve mcp

setup: ## Sync locked dependencies, optionally with EMBEDDING=<extra>
	@case "$$EMBEDDING" in *[!a-zA-Z0-9_-]*) echo "Invalid embedding extra" >&2; exit 2;; esac
	UV_PROJECT_ENVIRONMENT="$(venv)" uv sync --locked --group examples --extra api --extra sdk --extra mcp --extra hosted --extra qdrant $(if $(extra),--extra "$(extra)")

serve: ## Start the REST API using PROFILE
	$(engine) serve

mcp: ## Start the gateway using MCP_PROFILE
	@"$(bin)/retrieval-engine" --profile "$$MCP_PROFILE" mcp
