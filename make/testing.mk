##@ Testing
.PHONY: test test-unit test-integration test-e2e test-architecture ci

test: ## Run the complete test suite
	"$(bin)/pytest" -q

test-unit: ## Run unit and standalone contracts tests
	"$(bin)/pytest" -q tests/unit packages/retrieval-contracts/tests

test-integration: ## Run integration tests including live local MCP transports
	"$(bin)/pytest" -q tests/integration

test-e2e: ## Run end-to-end tests
	"$(bin)/pytest" -q tests/e2e

test-architecture: ## Verify import and layer boundaries
	"$(bin)/pytest" -q tests/architecture

ci: check check-skills test schemas-check dataset-validate benchmark ## Run the local CI checks
