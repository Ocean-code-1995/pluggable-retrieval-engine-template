##@ Python documentation
.PHONY: docstrings-check typing-report

docstrings-check: ## Check Google docstrings and complete Python signatures
	"$(bin)/ruff" check --select D,ANN --ignore D104 .
	"$(bin)/python" scripts/python_coverage.py --check

typing-report: ## Report documentation and signature coverage without importing modules
	"$(bin)/python" scripts/python_coverage.py
