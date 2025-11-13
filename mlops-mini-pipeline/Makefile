.PHONY: help install prep train eval package serve test lint format docker-build docker-up docker-down clean

help:  ## Show this help message
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	pip install -r requirements.txt

prep:  ## Prepare and validate data
	python src/data_prep.py

train:  ## Train the model
	python src/train.py

eval:  ## Evaluate the model with quality gates
	python src/evaluate.py

package:  ## Package model and artifacts
	@echo "Model and artifacts packaged in models/"
	@ls -lh models/

serve:  ## Start API server locally
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8001

test:  ## Run unit tests
	pytest tests/test_pipeline.py -v --tb=short

test-api:  ## Run API tests
	pytest tests/test_api.py -v --tb=short

test-contract:  ## Run contract tests
	pytest tests/test_contract.py -v --tb=short

test-all:  ## Run all tests with coverage
	pytest tests/ -v --cov=src --cov=api --cov-report=term-missing --cov-report=html

lint:  ## Run linting checks
	ruff check src/ api/ tests/
	mypy src/ api/ --ignore-missing-imports

format:  ## Format code with black and ruff
	black src/ api/ tests/
	ruff check src/ api/ tests/ --fix

docker-build:  ## Build Docker images
	docker-compose build

docker-up:  ## Start services with Docker Compose
	docker-compose up -d mlflow
	@echo "Waiting for MLflow to start..."
	@sleep 5
	docker-compose up -d trainer
	@echo "Waiting for training to complete..."
	@sleep 10
	docker-compose up -d api

docker-down:  ## Stop Docker Compose services
	docker-compose down

docker-logs:  ## View Docker logs
	docker-compose logs -f

docker-mlflow:  ## Open MLflow UI (run after docker-up)
	@echo "MLflow UI available at: http://localhost:5000"

clean:  ## Clean up generated files
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -f confusion_matrix.png

clean-models:  ## Clean trained models
	rm -rf models/*.pkl models/*.json

dev:  ## Set up development environment
	make install
	make format
	make lint
	@echo "\nDevelopment environment ready! Run 'make train' to train a model."

pipeline:  ## Run full ML pipeline locally
	@echo "Starting ML pipeline..."
	make train
	make eval
	@echo "\nPipeline complete! Run 'make serve' to start API."

ci:  ## Run CI pipeline locally
	make format
	make lint
	make test-all
	make train
	make eval
	make docker-build
	@echo "\nCI pipeline completed successfully!"
