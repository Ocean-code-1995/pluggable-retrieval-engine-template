##@ Docker Compose
compose = docker compose -f deployment/docker/compose.yaml
# Compose interpolates required variables even for commands that start nothing.
inspect_stack = RETRIEVAL__API__GRANTS='{}' $(compose) --profile mcp
.PHONY: docker-build up up-mcp down logs ps

docker-build: ## Build both service images
	$(inspect_stack) build

up: ## Start Qdrant and API with configured grants
	$(compose) up --build -d

up-mcp: ## Start the complete stack with configured authentication
	$(compose) --profile mcp up --build -d

down: ## Stop the stack and preserve volumes
	$(inspect_stack) down

logs: ## Follow service logs
	$(inspect_stack) logs -f

ps: ## List stack containers
	$(inspect_stack) ps
