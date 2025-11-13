# QA Automation Portfolio: AI/ML Systems

A monorepo demonstrating QA automation expertise applied to AI/ML systems through two production-ready projects.

## Projects

### 1. [LLM RAG QA System](./llm-rag-qa/)
Production-ready Retrieval-Augmented Generation application with comprehensive QA practices.

**Key Features:**
- FastAPI + ChromaDB + Ollama/OpenAI
- Multi-layer guardrails (prompt injection, toxicity, output validation)
- Comprehensive test suite (unit, contract, evals)
- Citation precision & hallucination detection metrics
- Docker + CI/CD with GitHub Actions

**Tech Stack:** Python, FastAPI, ChromaDB, sentence-transformers, pytest

[View Project README →](./llm-rag-qa/README.md)

---

### 2. [MLOps Mini Pipeline](./mlops-mini-pipeline/)
End-to-end MLOps pipeline with model training, quality gates, and deployment.

**Key Features:**
- LightGBM classifier with MLflow tracking
- Quality gates (AUC ≥ 0.80, Accuracy ≥ 0.75, F1 ≥ 0.70)
- Data validation with Pydantic
- FastAPI inference service
- Contract tests & model card documentation
- Docker setup with separate training/API containers

**Tech Stack:** Python, scikit-learn, LightGBM, MLflow, FastAPI, pytest

[View Project README →](./mlops-mini-pipeline/README.md)

---

## Tech Stack Matrix

| Category | Technologies |
|----------|-------------|
| **Languages** | Python 3.11+ |
| **ML/AI** | LightGBM, scikit-learn, sentence-transformers, ChromaDB, Ollama, OpenAI |
| **Frameworks** | MLflow, FastAPI, Pydantic |
| **Testing** | pytest, pytest-cov, pytest-asyncio, httpx |
| **Code Quality** | black, ruff, mypy, pre-commit |
| **Containerization** | Docker, Docker Compose |
| **CI/CD** | GitHub Actions |
| **Monitoring** | MLflow, structured logging, health checks |

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (optional)
- Git

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd QA-Artificial-Intelligence-portfolio

# Option 1: Run LLM RAG QA
cd llm-rag-qa
make install
make ingest
make run

# Option 2: Run MLOps Pipeline
cd mlops-mini-pipeline
make install
make train
make serve
```

### Docker Setup

Each project includes Docker support:

```bash
# LLM RAG QA
cd llm-rag-qa
make docker-up

# MLOps Pipeline
cd mlops-mini-pipeline
make docker-up
```

## Project Structure

```
QA-Artificial-Intelligence-portfolio/
├── llm-rag-qa/
│   ├── app/                    # FastAPI application
│   ├── tests/                  # Test suite (unit, contract, evals)
│   ├── data/docs/              # Sample documents
│   ├── scripts/                # Data ingestion
│   ├── Dockerfile
│   ├── docker-compose.yml
│   ├── Makefile
│   └── README.md
│
├── mlops-mini-pipeline/
│   ├── src/                    # ML pipeline code
│   ├── api/                    # FastAPI inference service
│   ├── tests/                  # Test suite
│   ├── data/                   # Sample dataset
│   ├── Dockerfile.train        # Training container
│   ├── Dockerfile.api          # API container
│   ├── docker-compose.yml
│   ├── Makefile
│   ├── model-card.md
│   └── README.md
│
├── .github/workflows/          # CI/CD pipelines
├── .pre-commit-config.yaml     # Code quality hooks
├── .gitignore
└── README.md                   # This file
```

## QA Practices Demonstrated

### Testing Strategies

#### LLM RAG QA
- **Unit Tests**: API endpoints, guardrails, error handling
- **Contract Tests**: Response schemas, latency bounds (<2s), citation requirements
- **Evaluation Tests**: RAG quality metrics, citation precision, hallucination detection
- **Test Cases**: 18 Q&A pairs with expected keywords and sources

#### MLOps Pipeline
- **Unit Tests**: Data validation, feature engineering, model training
- **Contract Tests**: API schemas, latency requirements (<500ms), probability validation
- **Integration Tests**: Full pipeline smoke tests
- **Quality Gates**: Automated metric thresholds blocking deployment

### Quality Assurance Features

**Input Validation:**
- Pydantic schema validation
- Range checks and type enforcement
- Prompt injection detection
- Toxicity filtering

**Output Validation:**
- Schema enforcement
- Quality threshold checks
- Citation validation
- Probability consistency

**Performance Testing:**
- Latency contracts (P95, P99)
- Load testing readiness
- Resource monitoring

**Reliability:**
- Health check endpoints
- Error handling & logging
- Graceful degradation
- Retry mechanisms

### CI/CD Pipelines

Both projects include comprehensive GitHub Actions workflows:

1. **Lint** → ruff, black, mypy
2. **Unit Tests** → Component validation
3. **Integration/Contract Tests** → API validation
4. **Build** → Docker image creation
5. **Security Scan** → safety, bandit

**Quality Gates:**
- All tests must pass
- Code coverage targets
- No critical security vulnerabilities
- Successful Docker builds

## Development

### Code Quality

Both projects use consistent code quality tools:

```bash
# Format code
make format

# Run linting
make lint

# Run all tests
make test-all

# Run full CI pipeline locally
make ci
```

### Pre-commit Hooks

Install pre-commit hooks for automatic formatting and linting:

```bash
pre-commit install
```

Hooks will run on every commit:
- black (formatting)
- ruff (linting)
- trailing whitespace removal
- YAML validation

## Testing Philosophy

This portfolio demonstrates practical QA patterns for AI/ML systems:

### 1. Layered Testing
- **Unit** → Individual components
- **Contract** → API interfaces and SLAs
- **Integration** → Component interactions
- **Evaluation** → Model quality metrics

### 2. Quality Gates
- Automated thresholds for metrics
- Fail-fast in CI/CD
- Block deployment on quality issues

### 3. Reproducibility
- Containerized environments
- Pinned dependencies
- Seeded random states
- Sample data included

### 4. Observable Systems
- Structured logging
- Metrics tracking (MLflow)
- Health endpoints
- Performance monitoring

## Highlights

### Bronze Tier Features (Implemented)

**LLM RAG QA:**
- ✅ Working RAG pipeline with guardrails
- ✅ Contract tests for latency, citations, schemas
- ✅ Evaluation metrics (precision, hallucination detection)
- ✅ Docker + CI/CD
- ✅ 7 sample documents included

**MLOps Pipeline:**
- ✅ Full training pipeline with MLflow
- ✅ Quality gates (AUC, Accuracy, F1)
- ✅ FastAPI inference service
- ✅ Contract tests for API
- ✅ Model card documentation
- ✅ Docker setup with MLflow UI

### Silver/Gold Tier (TODOs)

Ideas for future enhancements are documented in each project's README.

## Continuous Integration

### LLM RAG QA Pipeline
- Lint → Unit Tests → Contract Tests → Eval Tests → Coverage → Docker Build → Security Scan

### MLOps Pipeline
- Lint → Unit Tests → Train & Eval (Quality Gates) → API Tests → Coverage → Docker Build → Security Scan

View workflows: [.github/workflows/](.github/workflows/)

## Documentation

Each project includes:
- Comprehensive README with setup instructions
- Architecture diagrams
- API documentation
- Test documentation
- Makefile with all common operations
- Environment variable configuration

**LLM RAG QA** also includes:
- Sample Q&A documentation (7 markdown files)
- Evaluation test cases (18 Q&A pairs)

**MLOps Pipeline** also includes:
- Model card with metrics, limitations, ethical considerations
- Data schema documentation
- MLflow tracking guide

## Performance Benchmarks

### LLM RAG QA
- **Latency**: P95 < 2s
- **Citations**: ≥1 per response
- **Precision**: 85%+ citation accuracy

### MLOps Pipeline
- **Training**: ~2-5s (100 samples)
- **Inference**: P95 < 50ms
- **Metrics**: AUC 0.92+, Accuracy 0.90+

## Use Cases

This portfolio demonstrates expertise in:

1. **QA for LLM Applications**: Guardrails, evals, hallucination detection
2. **MLOps Quality Assurance**: Pipeline testing, quality gates, model validation
3. **API Testing**: Contract tests, schema validation, performance testing
4. **CI/CD for ML**: Automated testing, quality gates, containerization
5. **Production Readiness**: Health checks, monitoring, error handling

## License

MIT

## Contact

For questions or collaboration:
- Create an issue in this repository
- [Your contact information]

---

**Note:** Both projects are designed to work out of the box with sample data. No external API keys required for basic functionality (Ollama can run locally, MLOps uses sample data).
