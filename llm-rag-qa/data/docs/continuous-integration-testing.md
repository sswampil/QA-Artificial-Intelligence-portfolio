# Continuous Integration and Testing

## What is Continuous Integration (CI)?
Continuous Integration is the practice of automatically building and testing code changes as soon as they're committed to version control. It helps catch bugs early and ensures code quality.

## CI/CD Pipeline Stages

### 1. Code Commit
Developers push code to version control (Git):
```bash
git add .
git commit -m "Add user authentication feature"
git push origin feature/auth
```

### 2. Automated Build
CI system detects changes and triggers a build:
- Compile code (if needed)
- Install dependencies
- Run static analysis

### 3. Automated Testing
Run test suite in order of speed:
```
Fast ────────────────────────► Slow
Unit → Integration → E2E → Performance
```

### 4. Quality Gates
Define thresholds that must be met:
- Test pass rate: 100%
- Code coverage: ≥80%
- No critical security vulnerabilities
- Linting errors: 0
- Performance benchmarks met

### 5. Deployment
If all gates pass, code can be deployed to staging or production.

## CI Best Practices

### Fast Feedback
Developers should know within minutes if their changes broke anything:
- Optimize test execution time
- Run tests in parallel
- Use test result caching
- Fail fast on critical errors

### Reliable Tests
Flaky tests undermine trust in CI:
```python
# Bad - Flaky test due to timing
def test_async_operation():
    trigger_async_task()
    time.sleep(1)  # Hope it's done!
    assert get_result() == "complete"

# Good - Explicit wait
def test_async_operation():
    trigger_async_task()
    result = wait_for_condition(
        lambda: get_result() == "complete",
        timeout=5
    )
    assert result
```

### Test Isolation
Each test run should be independent:
- Use fresh test databases
- Clean up test data
- Don't rely on test execution order
- Reset global state

### Comprehensive Logging
When tests fail in CI, logs should help diagnose the issue:
```python
def test_api_endpoint():
    response = client.post("/users", json=data)
    logger.info(f"Request data: {data}")
    logger.info(f"Response status: {response.status_code}")
    logger.info(f"Response body: {response.json()}")
    assert response.status_code == 201
```

## Popular CI/CD Tools

### GitHub Actions
```yaml
name: CI
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest tests/ --cov
```

### GitLab CI
```yaml
test:
  stage: test
  script:
    - pip install -r requirements.txt
    - pytest tests/ --cov
  coverage: '/TOTAL.*\s+(\d+%)$/'
```

### Jenkins
Powerful but requires more setup. Good for complex pipelines and enterprise environments.

### CircleCI
Fast and easy to configure. Good for Docker-based workflows.

## Testing Strategies in CI

### Pull Request (PR) Testing
Run on every PR before merging:
- Unit tests
- Integration tests
- Linting and formatting
- Security scanning
- Code coverage check

### Main Branch Testing
More comprehensive testing after merge:
- Full test suite
- E2E tests
- Performance tests
- Build and push Docker images

### Scheduled Testing
Run periodically (nightly, weekly):
- Long-running tests
- Full regression suite
- Database migration tests
- Load testing
- Security scans

## Parallelization

### Test Parallelization
Run tests concurrently to save time:
```yaml
# GitHub Actions - Matrix strategy
strategy:
  matrix:
    python-version: [3.9, 3.10, 3.11]
    os: [ubuntu-latest, windows-latest, macos-latest]
```

### Split Test Suites
Divide tests across multiple runners:
```yaml
# Split into 3 parallel jobs
test-1:
  run: pytest tests/unit/
test-2:
  run: pytest tests/integration/
test-3:
  run: pytest tests/e2e/
```

## Code Coverage in CI

### Coverage Thresholds
Fail builds if coverage drops:
```python
# pytest.ini
[tool:pytest]
addopts = --cov=src --cov-fail-under=80
```

### Coverage Reports
Generate and publish coverage reports:
- Codecov
- Coveralls
- Built-in CI coverage features

### Coverage Trends
Track coverage over time to ensure it doesn't decrease:
```yaml
- name: Check coverage
  run: |
    coverage run -m pytest
    coverage report --fail-under=80
    coverage xml
- uses: codecov/codecov-action@v2
```

## Handling Failures

### Automatic Retries
For truly flaky tests (use sparingly):
```python
@pytest.mark.flaky(reruns=3, reruns_delay=2)
def test_external_api():
    response = requests.get("https://api.example.com")
    assert response.status_code == 200
```

### Notifications
Alert team when builds fail:
- Slack notifications
- Email alerts
- GitHub status checks

### Quarantine Tests
Temporarily disable chronically flaky tests while investigating:
```python
@pytest.mark.skip(reason="Flaky - investigating in TICKET-123")
def test_flaky_feature():
    pass
```

## Security in CI

### Secrets Management
Never commit secrets to code:
```yaml
- name: Run tests
  env:
    DATABASE_URL: ${{ secrets.DATABASE_URL }}
    API_KEY: ${{ secrets.API_KEY }}
```

### Dependency Scanning
Check for vulnerable dependencies:
- Dependabot (GitHub)
- Snyk
- OWASP Dependency-Check

### SAST (Static Application Security Testing)
Scan code for security issues:
- SonarQube
- CodeQL
- Bandit (Python)
- ESLint (JavaScript)
