# MLOps Mini Pipeline

End-to-end MLOps pipeline demonstrating model training, validation gates, deployment, and monitoring for software bug severity classification.

## Features

- **ML Pipeline**: Data prep → Train → Eval → Package → Serve
- **Model Training**: LightGBM/Random Forest binary classification
- **MLflow Integration**: Experiment tracking, model registry, metrics logging
- **Quality Gates**: Automated metric thresholds (AUC ≥ 0.80, Accuracy ≥ 0.75)
- **Data Validation**: Pydantic schemas, distribution checks
- **FastAPI Service**: Production-ready inference API
- **Contract Tests**: Schema validation, latency bounds, error handling
- **Docker Setup**: Separate containers for training and API
- **CI/CD Pipeline**: GitHub Actions with quality gates

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Raw Data  │─────▶│  Data Prep   │─────▶│  Training   │
└─────────────┘      │  Validation  │      │   MLflow    │
                     └──────────────┘      └──────┬──────┘
                                                   │
                                                   ▼
                     ┌──────────────┐      ┌─────────────┐
                     │ Quality Gates│◀─────│ Evaluation  │
                     │  AUC ≥ 0.80  │      │   Metrics   │
                     └──────┬───────┘      └─────────────┘
                            │ PASS
                            ▼
                     ┌──────────────┐      ┌─────────────┐
                     │    Model     │─────▶│  FastAPI    │
                     │   Registry   │      │  Inference  │
                     └──────────────┘      └─────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (optional)

### Local Setup

1. **Install dependencies:**
   ```bash
   cd mlops-mini-pipeline
   make install
   ```

2. **Train the model:**
   ```bash
   make train
   ```

3. **Evaluate with quality gates:**
   ```bash
   make eval
   ```

4. **Start API server:**
   ```bash
   make serve
   ```

5. **Test the API:**
   ```bash
   curl -X POST http://localhost:8001/predict \
     -H "Content-Type: application/json" \
     -d '{
       "component": "backend",
       "priority": "high",
       "reporter_experience": "senior",
       "issue_complexity": "complex",
       "lines_changed": 250,
       "test_coverage": 0.85,
       "age_days": 2,
       "num_comments": 5,
       "has_stacktrace": 1
     }'
   ```

### Docker Setup

1. **Start all services:**
   ```bash
   make docker-up
   ```
   This starts:
   - MLflow UI (http://localhost:5000)
   - Model training (runs once)
   - API service (http://localhost:8001)

2. **View logs:**
   ```bash
   make docker-logs
   ```

3. **Stop services:**
   ```bash
   make docker-down
   ```

## Project Structure

```
mlops-mini-pipeline/
├── src/
│   ├── config.py            # Configuration management
│   ├── validation.py        # Data validation (Pydantic)
│   ├── data_prep.py         # Data preparation & feature engineering
│   ├── train.py             # Model training with MLflow
│   └── evaluate.py          # Evaluation with quality gates
├── api/
│   ├── main.py              # FastAPI inference service
│   └── models.py            # API request/response models
├── tests/
│   ├── test_pipeline.py     # Pipeline component tests
│   ├── test_api.py          # API endpoint tests
│   └── test_contract.py     # Contract tests
├── data/
│   └── sample_data.csv      # Sample bug dataset
├── models/                  # Trained models (generated)
├── Dockerfile.train         # Training container
├── Dockerfile.api           # API container
├── docker-compose.yml
├── Makefile
├── model-card.md            # Model documentation
└── README.md
```

## API Endpoints

### POST /predict

Predict bug severity based on input features.

**Request:**
```json
{
  "component": "backend",
  "priority": "high",
  "reporter_experience": "senior",
  "issue_complexity": "complex",
  "lines_changed": 250,
  "test_coverage": 0.85,
  "age_days": 2,
  "num_comments": 5,
  "has_stacktrace": 1
}
```

**Response:**
```json
{
  "prediction": "high",
  "probabilities": {
    "low": 0.05,
    "medium": 0.15,
    "high": 0.80
  },
  "model_version": "1.0",
  "latency_ms": 12.5
}
```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_type": "lightgbm"
}
```

### GET /model-info

Get model metadata and performance metrics.

**Response:**
```json
{
  "model_type": "lightgbm",
  "training_date": "2024-01-15T10:30:00",
  "metrics": {
    "accuracy": 0.92,
    "f1": 0.89,
    "auc": 0.94
  },
  "features": {
    "count": 12,
    "names": ["component", "priority", ...]
  }
}
```

## Pipeline Stages

### 1. Data Preparation
```bash
make prep
```

- Load and validate data
- Schema validation (Pydantic)
- Distribution checks
- Feature engineering
- Train/test split

### 2. Model Training
```bash
make train
```

- Initialize LightGBM/Random Forest
- Log parameters to MLflow
- Train on prepared data
- Save model and preprocessors
- Log artifacts

### 3. Model Evaluation
```bash
make eval
```

- Calculate metrics (Accuracy, F1, AUC)
- **Quality Gate Validation:**
  - AUC ≥ 0.80
  - Accuracy ≥ 0.75
  - F1-Score ≥ 0.70
- Generate confusion matrix
- Save metrics JSON
- **Exit with error if gates fail**

### 4. Model Packaging
```bash
make package
```

- Model file (`.pkl`)
- Preprocessors (encoders, scaler)
- Feature names
- Metrics JSON
- Model card data

### 5. Serving
```bash
make serve
```

- Load model and preprocessors
- Start FastAPI server
- Expose prediction endpoints
- Health checks

## Testing

### Run All Tests
```bash
make test-all
```

### Test Suites

**Pipeline Tests:**
```bash
make test
```
- Data validation
- Feature engineering
- Model training
- Evaluation metrics

**API Tests:**
```bash
make test-api
```
- Endpoint functionality
- Input validation
- Error handling

**Contract Tests:**
```bash
make test-contract
```
- Response schemas
- Latency requirements (< 500ms)
- Probability validation
- Error response format

## Quality Gates

The pipeline enforces quality gates during evaluation:

| Metric | Threshold | Action if Failed |
|--------|-----------|------------------|
| AUC | ≥ 0.80 | Block deployment |
| Accuracy | ≥ 0.75 | Block deployment |
| F1-Score | ≥ 0.70 | Block deployment |

**In CI/CD:** Failed quality gates will fail the build and prevent deployment.

## Configuration

Environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_TYPE` | `lightgbm` | Model type (lightgbm, random_forest) |
| `MIN_AUC_THRESHOLD` | `0.80` | Minimum AUC for quality gate |
| `MIN_ACCURACY_THRESHOLD` | `0.75` | Minimum accuracy |
| `MIN_F1_THRESHOLD` | `0.70` | Minimum F1-score |
| `MLFLOW_TRACKING_URI` | `http://localhost:5000` | MLflow server URL |
| `DATA_PATH` | `data/sample_data.csv` | Training data path |

## MLflow Tracking

**Start MLflow UI:**
```bash
# Standalone
mlflow ui

# With Docker
make docker-mlflow
```

**MLflow UI:** http://localhost:5000

**Tracked Information:**
- Model parameters
- Training metrics
- Evaluation metrics
- Model artifacts
- Feature importance
- Confusion matrices

## Data Schema

### Input Features

| Feature | Type | Values | Description |
|---------|------|--------|-------------|
| `component` | categorical | ui, backend, database, api | Software component |
| `priority` | categorical | low, medium, high | Reported priority |
| `reporter_experience` | categorical | junior, mid, senior | Reporter experience |
| `issue_complexity` | categorical | simple, medium, complex | Issue complexity |
| `lines_changed` | numeric | 0-10000 | Lines of code changed |
| `test_coverage` | numeric | 0.0-1.0 | Test coverage percentage |
| `age_days` | numeric | 0-365 | Issue age in days |
| `num_comments` | numeric | ≥0 | Number of comments |
| `has_stacktrace` | binary | 0, 1 | Has stack trace |

### Target Variable

| Feature | Type | Values | Description |
|---------|------|--------|-------------|
| `severity` | categorical | low, medium, high | Bug severity level |

## Development

### Code Quality
```bash
make format  # Format with black & ruff
make lint    # Run linting checks
```

### Full Pipeline
```bash
make pipeline  # Run prep → train → eval
```

### CI Simulation
```bash
make ci  # Run full CI pipeline locally
```

## CI/CD Pipeline

GitHub Actions workflow:

1. **Lint** - ruff, black, mypy
2. **Unit Tests** - Pipeline components
3. **Train & Eval** - With quality gates
4. **API Tests** - Contract tests
5. **Coverage** - Track test coverage
6. **Docker Build** - Build images
7. **Security Scan** - safety, bandit

**Quality Gates in CI:**
- All tests must pass
- Model must meet metric thresholds
- Code must pass linting
- Docker images must build

## Performance Benchmarks

**Training Time:** ~2-5 seconds (100 samples)

**Inference Latency:**
- P50: ~10ms
- P95: ~30ms
- P99: ~50ms

**Model Performance (on sample data):**
- Accuracy: 0.90-0.95
- F1-Score: 0.85-0.92
- AUC: 0.92-0.96

## Makefile Commands

| Command | Description |
|---------|-------------|
| `make help` | Show all available commands |
| `make install` | Install Python dependencies |
| `make train` | Train the model |
| `make eval` | Evaluate with quality gates |
| `make serve` | Start API server |
| `make test-all` | Run all tests with coverage |
| `make lint` | Run linting checks |
| `make format` | Format code |
| `make docker-up` | Start Docker services |
| `make docker-down` | Stop Docker services |
| `make pipeline` | Run full ML pipeline |
| `make ci` | Run full CI pipeline locally |

## Model Card

See [model-card.md](model-card.md) for detailed model documentation including:
- Model details and architecture
- Training data and features
- Performance metrics
- Limitations and ethical considerations
- Deployment guidelines

## Troubleshooting

### Model Not Found
```bash
# Train a model first
make train
```

### Quality Gates Failing
```bash
# Check metrics
cat models/metrics.json

# Review MLflow experiments
mlflow ui

# Adjust thresholds in .env if needed
```

### API Not Starting
```bash
# Check if model exists
ls -la models/

# Verify port is free
lsof -i :8001

# Check Docker logs
make docker-logs
```

## Future Enhancements

**Silver Tier:**
- [ ] Hyperparameter tuning with Optuna
- [ ] Cross-validation
- [ ] Feature selection
- [ ] Model versioning
- [ ] A/B testing framework

**Gold Tier:**
- [ ] Real-time prediction drift monitoring
- [ ] Automated retraining pipeline
- [ ] Multi-model ensembles
- [ ] Kubernetes deployment
- [ ] Distributed training with Spark

## License

MIT

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure `make ci` passes
5. Submit a pull request
