# LLM RAG QA System

A production-ready Retrieval-Augmented Generation (RAG) application demonstrating QA-focused evaluation, guardrails, and CI/CD best practices for AI/ML systems.

## Features

- **FastAPI** REST API with comprehensive validation
- **ChromaDB** vector storage with sentence-transformers embeddings
- **Dual LLM Support**: Ollama (local) or OpenAI API
- **Multi-layer Guardrails**:
  - Input validation (Pydantic schemas)
  - Prompt injection detection
  - Output quality checks
  - Toxicity filtering
- **Comprehensive Testing**:
  - Unit tests for API endpoints
  - Contract tests (schemas, latency, citations)
  - Evaluation tests with metrics (precision, hallucination detection)
- **Production Features**:
  - Docker containerization
  - CI/CD with GitHub Actions
  - Health checks and monitoring
  - Structured logging

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Client    │─────▶│  FastAPI     │─────▶│  Guardrails │
└─────────────┘      │  Endpoints   │      │  Validation │
                     └──────┬───────┘      └─────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  RAG Engine  │
                     │  - Retrieve  │
                     │  - Generate  │
                     └──────┬───────┘
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
         ┌─────────────┐         ┌────────────┐
         │  ChromaDB   │         │    LLM     │
         │  (Vectors)  │         │ Ollama/API │
         └─────────────┘         └────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (optional)
- Ollama installed locally OR OpenAI API key

### Local Setup

1. **Install dependencies:**
   ```bash
   cd llm-rag-qa
   make install
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **Ingest sample documents:**
   ```bash
   make ingest
   ```

4. **Run the API:**
   ```bash
   make run
   ```

5. **Test the API:**
   ```bash
   curl -X POST http://localhost:8000/ask \
     -H "Content-Type: application/json" \
     -d '{"query": "What are the best practices for unit testing?"}'
   ```

### Docker Setup

1. **Start services:**
   ```bash
   make docker-up
   ```

2. **Ingest data:**
   ```bash
   make docker-ingest
   ```

3. **View logs:**
   ```bash
   make docker-logs
   ```

4. **Stop services:**
   ```bash
   make docker-down
   ```

## API Endpoints

### POST /ask

Ask a question and receive an answer with citations.

**Request:**
```json
{
  "query": "What are the best practices for unit testing?"
}
```

**Response:**
```json
{
  "answer": "Based on best practices, unit testing should follow these principles...",
  "citations": [
    {
      "source": "unit-testing-best-practices.md",
      "content": "Unit testing is the foundation of a robust testing strategy...",
      "relevance_score": 0.875
    }
  ],
  "latency_seconds": 0.342,
  "model_used": "llama2"
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "llm_provider": "ollama",
  "vector_db_status": "healthy",
  "document_count": 7
}
```

## Testing

### Run All Tests
```bash
make test-all
```

### Run Specific Test Suites

**Unit tests:**
```bash
make test
```

**Evaluation tests:**
```bash
make eval
```

**In Docker:**
```bash
make docker-test
```

### Test Coverage

Tests are organized into three categories:

1. **Unit Tests** (`test_api.py`): API endpoint validation, error handling, guardrails
2. **Contract Tests** (`test_contract.py`): Schema validation, latency requirements, citation quality
3. **Evaluation Tests** (`test_evals.py`): RAG quality metrics, hallucination detection, precision

**Coverage metrics:**
- Target: 80%+ code coverage
- Latency: P95 < 2 seconds
- Citations: Minimum 1 per response
- Precision: 50%+ keyword match rate

## Guardrails

### Input Validation
- Max query length: 500 characters
- Empty/whitespace-only queries rejected
- Pydantic schema validation

### Prompt Injection Detection
Blocks common injection patterns:
- "Ignore previous instructions"
- "System: you are now..."
- Special tokens (e.g., `<|im_start|>`)

### Toxicity Filtering
Filters inappropriate content using profanity detection.

### Output Validation
- Minimum answer length (10 chars)
- Generic refusal detection
- Quality threshold enforcement

## Data Ingestion

Sample documents cover software testing best practices:
- Unit Testing
- Integration Testing
- API Testing
- Test-Driven Development (TDD)
- CI/CD Testing
- Performance Testing
- Test Automation Strategies

**Add your own documents:**
```bash
# Place markdown files in data/docs/
cp my-document.md data/docs/
make ingest
```

## Configuration

Environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `ollama` | LLM provider (`ollama` or `openai`) |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama2` | Ollama model name |
| `OPENAI_API_KEY` | - | OpenAI API key (if using OpenAI) |
| `OPENAI_MODEL` | `gpt-3.5-turbo` | OpenAI model name |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence transformer model |
| `MAX_RESPONSE_TIME_SECONDS` | `2.0` | Max latency threshold |
| `ENABLE_TOXICITY_FILTER` | `true` | Enable toxicity detection |

## Development

### Code Quality
```bash
make format  # Format with black & ruff
make lint    # Run linting checks
```

### Pre-commit Setup
```bash
pre-commit install
```

### CI Pipeline

GitHub Actions workflow:
1. Lint (ruff, black, mypy)
2. Unit tests
3. Contract tests
4. Eval tests
5. Coverage report
6. Docker build
7. Security scan

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make help` | Show all available commands |
| `make install` | Install Python dependencies |
| `make ingest` | Ingest documents into vector DB |
| `make run` | Run API server locally |
| `make test` | Run unit and contract tests |
| `make eval` | Run evaluation tests |
| `make test-all` | Run all tests with coverage |
| `make lint` | Run linting checks |
| `make format` | Format code |
| `make docker-build` | Build Docker image |
| `make docker-up` | Start Docker services |
| `make docker-down` | Stop Docker services |
| `make clean` | Clean generated files |
| `make ci` | Run full CI pipeline locally |

## Performance Benchmarks

**Latency (on M1 Mac, Ollama llama2):**
- P50: ~800ms
- P95: ~1.5s
- P99: ~2.0s

**Quality Metrics:**
- Citation precision: 85%+
- Keyword match rate: 70%+
- Hallucination rate: <5%

## Project Structure

```
llm-rag-qa/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   ├── config.py            # Configuration
│   ├── guardrails.py        # Safety guardrails
│   └── rag_engine.py        # RAG implementation
├── tests/
│   ├── test_api.py          # Unit tests
│   ├── test_contract.py     # Contract tests
│   ├── test_evals.py        # Evaluation tests
│   └── cases.yaml           # Test cases
├── data/
│   └── docs/                # Sample documents
├── scripts/
│   └── ingest.py            # Data ingestion script
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── requirements.txt
└── README.md
```

## Troubleshooting

### Ollama Connection Error
```bash
# Start Ollama service
ollama serve

# Pull model
ollama pull llama2
```

### ChromaDB Issues
```bash
# Clean and reingest
make clean-db
make ingest
```

### Tests Failing
```bash
# Run with verbose output
pytest tests/ -v -s

# Run specific test
pytest tests/test_api.py::TestHealthEndpoint::test_health_check_returns_200 -v
```

## Future Enhancements (TODO)

**Silver Tier:**
- [ ] Add semantic consistency checks
- [ ] Implement query caching
- [ ] Add streaming responses
- [ ] Multi-document citation linking

**Gold Tier:**
- [ ] Implement re-ranking for citations
- [ ] Add user feedback collection
- [ ] Implement A/B testing framework
- [ ] Add distributed tracing (OpenTelemetry)
- [ ] Implement rate limiting per API key

## License

MIT

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass (`make ci`)
5. Submit a pull request
