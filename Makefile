COMPOSE := docker compose
WORKER  := $(COMPOSE) run --rm worker

.PHONY: help build validate run test export dashboard dashboard-dev clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

build: ## Build the worker image (python)
	$(COMPOSE) build worker

validate: build ## Validate every scenario
	$(WORKER) rollbacklab validate

run: build ## Simulate every scenario -> results/results.json (rollback converges, naive desyncs)
	$(WORKER) rollbacklab run --check

test: build ## Run the test suite
	$(WORKER) pytest

export: build ## Export AI-training data (dataset/)
	$(WORKER) rollbacklab export

dashboard: ## Build the static dashboard (interactive netcode demo + charts)
	@mkdir -p dashboard/public && cp results/results.json dashboard/public/results.json
	cd dashboard && npm install && npm run build
	@echo "Static site in dashboard/out/"

dashboard-dev: ## Dashboard in dev mode
	@mkdir -p dashboard/public && cp results/results.json dashboard/public/results.json
	cd dashboard && npm install && npm run dev

clean: ## Remove generated artifacts
	rm -rf dashboard/.next dashboard/out dashboard/public/results.json
