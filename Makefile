# Variables
PYTHON_MODULE=genai_papers_tool
PYTHON_ENV_MANAGER=uv
PYTHON_ENV_FILE=reqs/requirements.txt
TEST_DIR=tests
SRC_DIR=src

.PHONY: help install test scan clean

help: ## Show this help message
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "; printf "\t"}# {print $$2}' | column -t -s ':'

# ensure-uv: ## Ensure uv is installed
# 	@which $(PYTHON_ENV_MANAGER) > /dev/null 2>&1 || (echo "Installing uv..." && pip install uv)

install: ## Install dependencies using uv
	$(PYTHON_ENV_MANAGER) pip install -r $(PYTHON_ENV_FILE)

test: ## Run unit tests with coverage report
	$(PYTHON_ENV_MANAGER) pip install pytest coverage pytest-cov docling-parse rtree
	$(PYTHON_ENV_MANAGER) run coverage run -m pytest $(TEST_DIR) --cov=$(SRC_DIR) --cov-report=term-missing --cov-report=html:coverage_html

scan: ## Run Snyk code scan
	snyk code test --exclude="tests/,**/test_*.py" --severity-threshold=high

opensource-scan: ## Run Snyk open source scan
	snyk test --file=$(PYTHON_ENV_FILE) --severity-threshold=high -- --allow-missing

clean: ## Remove build and coverage artifacts
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf coverage_html/
	rm -rf .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
