##@ Benchmarks
SUITE ?= embedding_comparison
STRATEGY ?=
RUN ?=
export SUITE STRATEGY RUN
.PHONY: benchmark benchmark-suite benchmark-report

benchmark: ## Evaluate PROFILE with an optional STRATEGY in memory
	"$(bin)/python" -m evaluation.benchmark "$$PROFILE" $(if $(DATASET),--dataset "$$DATASET") $(if $(STRATEGY),--strategy "$$STRATEGY")

benchmark-suite: ## Compare retrieval combinations on DATASET
	.venv/bin/python -m evaluation.experiments.runner --suite "$$SUITE" --dataset $(dataset)

benchmark-report: ## Replay rankings from RUN or the latest completed suite
	.venv/bin/python -m evaluation.experiments.runner --report $(if $(RUN),"$$RUN")
