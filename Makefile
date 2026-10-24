# Variables
PYTHON_MODULE=genai_papers_tool
PYTHON_ENV_MANAGER=uv
PYTHON_ENV_FILE=reqs/requirements.txt
TEST_DIR=tests
SRC_DIR=src

# Container Variables
AWS_REGION ?= ap-south-1
CLUSTER_NAME ?= genai-papers-n8n-eks-cluster
IMAGE_TAG ?= latest
DOCKER_PLATFORM ?= linux/amd64
N8N_IMAGE_NAME ?= $(CLUSTER_NAME)-n8n
RUNNER_IMAGE_NAME ?= $(CLUSTER_NAME)-n8n-runner
AWS_ACCOUNT_ID ?= $(shell aws sts get-caller-identity --query Account --output text 2>/dev/null)
ECR_REGISTRY ?= $(AWS_ACCOUNT_ID).dkr.ecr.$(AWS_REGION).amazonaws.com

.PHONY: help install test scan opensource-scan clean build-n8n build-n8n-runner build-n8n-images ecr-login push-n8n-images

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

build-n8n: ## Build custom n8n engine Docker image
	docker build --platform $(DOCKER_PLATFORM) -t $(N8N_IMAGE_NAME):$(IMAGE_TAG) -f n8n-compose/Dockerfile .

build-n8n-runner: ## Build custom n8n runner Docker image
	docker build --platform $(DOCKER_PLATFORM) -t $(RUNNER_IMAGE_NAME):$(IMAGE_TAG) -f n8n-compose/Dockerfile.runner .

build-n8n-images: build-n8n build-n8n-runner ## Build both n8n and runner Docker images

ecr-login: ## Log in to AWS ECR
	aws ecr get-login-password --region $(AWS_REGION) | docker login --username AWS --password-stdin $(ECR_REGISTRY)

push-n8n-images: ecr-login ## Tag and push n8n images to AWS ECR
	docker tag $(N8N_IMAGE_NAME):$(IMAGE_TAG) $(ECR_REGISTRY)/$(N8N_IMAGE_NAME):$(IMAGE_TAG)
	docker tag $(RUNNER_IMAGE_NAME):$(IMAGE_TAG) $(ECR_REGISTRY)/$(RUNNER_IMAGE_NAME):$(IMAGE_TAG)
	docker push $(ECR_REGISTRY)/$(N8N_IMAGE_NAME):$(IMAGE_TAG)
	docker push $(ECR_REGISTRY)/$(RUNNER_IMAGE_NAME):$(IMAGE_TAG)

clean: ## Remove build and coverage artifacts
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf coverage_html/
	rm -rf .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +

