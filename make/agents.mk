##@ Agent skills
.PHONY: check-skills sync-skills
check-skills: ## Check skill metadata, links and generated copies
	.venv/bin/python scripts/agents/sync_skills.py

sync-skills: ## Regenerate Claude skills from .agents/skills
	.venv/bin/python scripts/agents/sync_skills.py --write
