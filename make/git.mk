##@ Git and quality gates
.PHONY: hooks-install check-commit-msg check-branch secret-scan pre-commit pre-push
unexport MSG
export SUBJECT := $(value MSG)

hooks-install: ## Install commit and push hooks in the current checkout
	.venv/bin/pre-commit install

check-commit-msg: ## Validate MSG as a commit subject or PR title
	@.venv/bin/python scripts/git/check_commit_message.py --subject="$$SUBJECT"

check-branch: ## Validate the current working branch for a PR to main
	.venv/bin/python scripts/git/check_branch_policy.py

secret-scan: ## Scan tracked and non-ignored untracked source files
	.venv/bin/python scripts/git/scan.py

pre-commit: ## Run pre-commit checks against the Git index
	.venv/bin/pre-commit run --hook-stage pre-commit

pre-push: check test-unit test-architecture schemas-check check-skills ## Run the local push checks
	.venv/bin/pytest -q tests/contract
