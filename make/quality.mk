##@ Code quality
.PHONY: lint format format-check typecheck check

lint: ## Check Python lint rules
	"$(bin)/ruff" check .

format: ## Format Python files in place
	"$(bin)/ruff" format .

format-check: ## Check formatting without editing files
	"$(bin)/ruff" format --check .

typecheck: ## Check engine and contract types
	"$(bin)/mypy" src packages/retrieval-contracts/src

check: lint format-check typecheck ## Run all static checks

##@ Retrieval handbook
.PHONY: theory-figures theory-check
theory-figures: ## Regenerate retrieval handbook SVG illustrations
	"$(bin)/python" -m scripts.theory.generate

theory-check: ## Check the equations, examples, diagrams and links
	"$(bin)/pytest" -q tests/unit/test_handbook.py
