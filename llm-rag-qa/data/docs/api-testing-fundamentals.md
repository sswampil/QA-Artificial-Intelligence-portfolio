# API Testing Fundamentals

## What is API Testing?
API testing validates that application programming interfaces work correctly, securely, and efficiently. It focuses on the business logic layer rather than the UI.

## Types of API Testing

### 1. Functional Testing
Verifies that the API functions according to specifications:
- Correct response for valid requests
- Appropriate error messages for invalid requests
- Data validation and constraints
- Business logic implementation

### 2. Contract Testing
Ensures API providers and consumers agree on the interface:
- Request/response schemas match expectations
- Required fields are present
- Data types are correct
- Breaking changes are detected early

### 3. Performance Testing
Evaluates API responsiveness and stability:
- **Load testing**: Normal expected load
- **Stress testing**: Beyond normal capacity
- **Spike testing**: Sudden traffic increases
- **Endurance testing**: Sustained load over time

### 4. Security Testing
Identifies vulnerabilities:
- Authentication and authorization
- Input validation and sanitization
- SQL injection prevention
- Rate limiting
- HTTPS enforcement

## REST API Testing Best Practices

### Test HTTP Methods
Verify all CRUD operations:
```python
def test_user_crud():
    # CREATE
    response = client.post("/users", json={"name": "Alice"})
    assert response.status_code == 201
    user_id = response.json()["id"]

    # READ
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200

    # UPDATE
    response = client.put(f"/users/{user_id}", json={"name": "Bob"})
    assert response.status_code == 200

    # DELETE
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204
```

### Validate Response Schemas
Use JSON Schema or Pydantic models:
```python
def test_user_response_schema():
    response = client.get("/users/1")
    data = response.json()

    assert "id" in data
    assert "name" in data
    assert "email" in data
    assert isinstance(data["id"], int)
    assert isinstance(data["name"], str)
```

### Test Status Codes
Verify appropriate HTTP status codes:
- **200 OK**: Successful GET/PUT
- **201 Created**: Successful POST
- **204 No Content**: Successful DELETE
- **400 Bad Request**: Invalid input
- **401 Unauthorized**: Missing/invalid auth
- **404 Not Found**: Resource doesn't exist
- **500 Internal Server Error**: Server error

### Test Headers
Validate response headers:
```python
def test_api_headers():
    response = client.get("/users")
    assert response.headers["Content-Type"] == "application/json"
    assert "X-RateLimit-Remaining" in response.headers
```

## API Performance Testing

### Latency Requirements
Define acceptable response times:
- **P50**: 200ms (50% of requests)
- **P95**: 500ms (95% of requests)
- **P99**: 1000ms (99% of requests)

### Load Testing Example
```python
def test_api_under_load():
    import concurrent.futures

    def make_request():
        return client.get("/users")

    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
        futures = [executor.submit(make_request) for _ in range(1000)]
        results = [f.result() for f in futures]

    success_rate = sum(1 for r in results if r.status_code == 200) / len(results)
    assert success_rate >= 0.99  # 99% success rate
```

## API Security Testing

### Authentication Testing
Test authentication mechanisms:
```python
def test_protected_endpoint_requires_auth():
    # Without token
    response = client.get("/protected")
    assert response.status_code == 401

    # With valid token
    response = client.get("/protected", headers={"Authorization": "Bearer valid_token"})
    assert response.status_code == 200
```

### Input Validation
Test for injection attacks:
```python
def test_sql_injection_prevention():
    malicious_input = {"name": "'; DROP TABLE users; --"}
    response = client.post("/users", json=malicious_input)
    assert response.status_code == 400
```

## Tools for API Testing
- **Postman**: Manual and automated testing
- **REST Assured**: Java-based API testing
- **Tavern**: YAML-based Python testing
- **Newman**: CLI for Postman collections
- **Apache JMeter**: Performance testing
- **Insomnia**: API client and testing

## Documentation Testing
Ensure API documentation is accurate:
- OpenAPI/Swagger specs match implementation
- Examples in docs actually work
- All endpoints are documented
- Authentication requirements are clear
