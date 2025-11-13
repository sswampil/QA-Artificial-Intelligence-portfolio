.PHONY: help install ingest run test eval lint format docker-build docker-up docker-down clean

help:  ## Show this help message
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	pip install -r requirements.txt

ingest:  ## Ingest documents into ChromaDB
	python scripts/ingest.py data/docs

run:  ## Run the API server locally
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:  ## Run unit and contract tests
	pytest tests/test_api.py tests/test_contract.py -v --tb=short

eval:  ## Run evaluation tests
	pytest tests/test_evals.py -v --tb=short

test-all:  ## Run all tests with coverage
	pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html

lint:  ## Run linting checks
	ruff check app/ tests/ scripts/
	mypy app/ --ignore-missing-imports

format:  ## Format code with black and ruff
	black app/ tests/ scripts/
	ruff check app/ tests/ scripts/ --fix

docker-build:  ## Build Docker image
	docker-compose build

docker-up:  ## Start services with Docker Compose
	docker-compose up -d

docker-down:  ## Stop Docker Compose services
	docker-compose down

docker-logs:  ## View Docker logs
	docker-compose logs -f rag-api

docker-test:  ## Run tests in Docker container
	docker-compose exec rag-api pytest tests/ -v

docker-ingest:  ## Run data ingestion in Docker
	docker-compose exec rag-api python scripts/ingest.py data/docs

clean:  ## Clean up generated files
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

clean-db:  ## Clean ChromaDB data
	rm -rf chroma_db/

dev:  ## Set up development environment
	make install
	make format
	make lint
	@echo "\nDevelopment environment ready! Run 'make ingest' to load data, then 'make run' to start the server."

ci:  ## Run CI pipeline locally
	make format
	make lint
	make test-all
	make docker-build
	@echo "\nCI pipeline completed successfully!"
