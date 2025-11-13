# Integration Testing Guide

## What is Integration Testing?
Integration testing verifies that different modules or services work together correctly. It sits between unit tests and end-to-end tests in the testing pyramid.

## When to Use Integration Tests
- Testing API endpoints with database interactions
- Verifying message queue integrations
- Testing external service connections
- Validating data flow between components

## Best Practices

### 1. Test Realistic Scenarios
Integration tests should mirror real-world usage patterns. Use realistic test data and scenarios that users will actually encounter.

### 2. Use Test Databases
Never run integration tests against production databases. Use:
- In-memory databases (SQLite, H2)
- Containerized databases (Docker)
- Dedicated test database instances

### 3. Clean Up After Tests
Ensure tests clean up their data to avoid interference:
```python
@pytest.fixture
def db_session():
    # Setup
    session = create_test_session()
    yield session
    # Teardown
    session.rollback()
    session.close()
```

### 4. Test Error Handling
Don't just test happy paths. Verify that your system handles failures gracefully:
- Network timeouts
- Database connection failures
- Invalid responses from external services

## Contract Testing
Contract testing ensures that services communicate correctly:
- **Provider contract**: What the service promises to return
- **Consumer contract**: What the client expects to receive

Tools: Pact, Spring Cloud Contract

## Database Testing
When testing database interactions:
1. Use transactions that rollback after tests
2. Test both reads and writes
3. Verify data constraints and relationships
4. Test migration scripts

## API Integration Testing
For REST APIs, test:
- Request/response schemas
- HTTP status codes
- Authentication and authorization
- Rate limiting
- Error responses

Example:
```python
def test_create_user_api():
    response = client.post("/users", json={"name": "Alice"})
    assert response.status_code == 201
    assert response.json()["name"] == "Alice"
    assert "id" in response.json()
```

## Test Isolation
Integration tests should be isolated from each other. Use:
- Separate test databases per test suite
- Docker containers that are created and destroyed
- Database transactions with rollback

## Performance Considerations
Integration tests are slower than unit tests:
- Keep them focused and minimal
- Run them in parallel when possible
- Use test data builders to reduce setup time

## Mocking External Services
For third-party services:
- Use service virtualization (WireMock, VCR)
- Record and replay HTTP interactions
- Mock only at system boundaries
