##@ Example datasets
DATASET ?=
export DATASET
dataset = "$${DATASET:-northstar}"
.PHONY: dataset-generate dataset-process dataset-validate dataset-demo

dataset-generate: ## Recreate synthetic Word files from outlines (default northstar)
	"$(bin)/python" -m examples.preprocessing.pipeline generate $(dataset)

dataset-process: ## Convert the source documents to contracts and JSONL
	"$(bin)/python" -m examples.preprocessing.pipeline process $(dataset)

dataset-validate: ## Verify Word, JSON, JSONL and question references agree
	"$(bin)/python" -m evaluation.datasets $(dataset)

dataset-demo: ## Show one ranked result and its agent evidence in memory
	"$(bin)/python" -m examples.datasets.demo $(dataset) "$$PROFILE" $(if $(filter command line environment,$(origin QUERY)),--query "$$SEARCH_QUERY")
