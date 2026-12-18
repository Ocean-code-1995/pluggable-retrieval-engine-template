.DEFAULT_GOAL := help

# The default environment has no local neural model dependencies.
EMBEDDING ?=
PROFILE ?= configurations/$(if $(EMBEDDING),$(EMBEDDING),$(if $(filter ingest search,$@),disk,local)).yaml
DATA ?= examples/data/chunks.json
KIND ?= chunks
QUERY ?= library hours
MCP_PROFILE ?= configurations/mcp.yaml

# Prefer the explicit extra, then an installed environment matching the profile.
profile_name = $(basename $(notdir $(PROFILE)))
installed_extra = $(if $(wildcard .venv-$(profile_name)/pyvenv.cfg),$(profile_name))
extra = $(if $(EMBEDDING),$(EMBEDDING),$(installed_extra))
venv = .venv$(if $(extra),-$(extra))
bin = $(venv)/bin
engine = "$(bin)/retrieval-engine" --profile "$$PROFILE"
export PROFILE DATA KIND MCP_PROFILE
unexport QUERY
export SEARCH_QUERY := $(value QUERY)

include make/development.mk
include make/git.mk
include make/agents.mk
include make/quality.mk
include make/documentation.mk
include make/testing.mk
include make/datasets.mk
include make/retrieval.mk
include make/benchmarks.mk
include make/docker.mk
include make/packaging.mk

.PHONY: help
help: ## Show commands by category
	@awk '/^##@ / { print "\n" substr($$0, 5) } /^[a-z-]+:.*## / { split($$0, a, "## "); sub(/:.*/, "", a[1]); printf "  %-20s %s\n", a[1], a[2] }' $(MAKEFILE_LIST)
