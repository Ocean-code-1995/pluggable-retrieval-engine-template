##@ Packaging and maintenance
.PHONY: build schemas schemas-check clean

build: ## Build both wheels and source distributions
	uv build --all-packages

schemas: ## Regenerate versioned JSON schemas
	"$(bin)/python" scripts/export_schemas.py

schemas-check: ## Check for schema drift without editing files
	"$(bin)/python" scripts/export_schemas.py --check

clean: ## Clear Python tooling caches only
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	find src packages tests evaluation examples scripts -type d -name __pycache__ -prune -exec rm -rf {} +
