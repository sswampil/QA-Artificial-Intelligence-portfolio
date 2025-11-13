"""Contract tests for API schemas, latency, and error handling."""

import time
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    """Create test client."""
    try:
        from api.main import app
        return TestClient(app)
    except FileNotFoundError:
        pytest.skip("Model not trained yet - run 'make train' first")


class TestResponseSchemaContract:
    """Contract tests for API response schemas."""

    def test_health_schema_contract(self, client):
        """Health endpoint must return expected schema."""
        response = client.get("/health")
        assert response.status_code == 200

        data = response.json()

        # Required fields
        assert "status" in data, "Health response must include 'status'"
        assert "model_loaded" in data, "Health response must include 'model_loaded'"
        assert "model_type" in data, "Health response must include 'model_type'"

        # Field types
        assert isinstance(data["status"], str), "status must be string"
        assert isinstance(data["model_loaded"], bool), "model_loaded must be boolean"
        assert isinstance(data["model_type"], str), "model_type must be string"

    def test_predict_schema_contract(self, client):
        """Predict endpoint must return expected schema."""
        request = {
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

        response = client.post("/predict", json=request)
        assert response.status_code == 200

        data = response.json()

        # Required fields
        required_fields = ["prediction", "probabilities", "model_version", "latency_ms"]
        for field in required_fields:
            assert field in data, f"Response must include '{field}'"

        # Field types
        assert isinstance(data["prediction"], str), "prediction must be string"
        assert isinstance(data["probabilities"], dict), "probabilities must be dict"
        assert isinstance(data["model_version"], str), "model_version must be string"
        assert isinstance(data["latency_ms"], (int, float)), "latency_ms must be numeric"

        # Prediction value
        assert data["prediction"] in ["low", "medium", "high"], (
            "prediction must be low, medium, or high"
        )

        # Probabilities structure
        probs = data["probabilities"]
        assert "low" in probs, "probabilities must include 'low'"
        assert "medium" in probs, "probabilities must include 'medium'"
        assert "high" in probs, "probabilities must include 'high'"

        for severity, prob in probs.items():
            assert 0.0 <= prob <= 1.0, f"{severity} probability must be in [0, 1]"

        # Probabilities should sum to ~1.0
        total = sum(probs.values())
        assert 0.99 <= total <= 1.01, f"Probabilities sum to {total}, expected ~1.0"


class TestLatencyContract:
    """Contract tests for response time requirements."""

    def test_health_latency(self, client):
        """Health endpoint must respond within 200ms."""
        start = time.time()
        response = client.get("/health")
        latency = time.time() - start

        assert response.status_code == 200
        assert latency < 0.2, f"Health check took {latency:.3f}s, expected < 0.2s"

    def test_predict_latency(self, client):
        """Predict endpoint must respond within 500ms."""
        request = {
            "component": "api",
            "priority": "medium",
            "reporter_experience": "mid",
            "issue_complexity": "medium",
            "lines_changed": 100,
            "test_coverage": 0.90,
            "age_days": 5,
            "num_comments": 3,
            "has_stacktrace": 0
        }

        start = time.time()
        response = client.post("/predict", json=request)
        latency = time.time() - start

        assert response.status_code == 200
        assert latency < 0.5, f"Prediction took {latency:.3f}s, expected < 0.5s"

        # Also check reported latency
        reported_latency_ms = response.json()["latency_ms"]
        assert reported_latency_ms < 500, (
            f"Reported latency {reported_latency_ms}ms exceeds 500ms"
        )

    def test_consistent_latency(self, client):
        """Latency should be consistent across multiple requests."""
        request = {
            "component": "ui",
            "priority": "low",
            "reporter_experience": "junior",
            "issue_complexity": "simple",
            "lines_changed": 20,
            "test_coverage": 0.95,
            "age_days": 10,
            "num_comments": 1,
            "has_stacktrace": 0
        }

        latencies = []
        for _ in range(5):
            start = time.time()
            response = client.post("/predict", json=request)
            latency = time.time() - start

            assert response.status_code == 200
            latencies.append(latency)

        # Check variance
        avg_latency = sum(latencies) / len(latencies)
        for latency in latencies:
            # Each latency should be within 50% of average
            assert abs(latency - avg_latency) / avg_latency < 0.5, (
                f"Latency variance too high: {latencies}"
            )


class TestInputValidationContract:
    """Contract tests for input validation."""

    def test_required_fields_validation(self, client):
        """All required fields must be validated."""
        required_fields = [
            "component",
            "priority",
            "reporter_experience",
            "issue_complexity",
            "lines_changed",
            "test_coverage",
            "age_days",
            "num_comments",
            "has_stacktrace"
        ]

        base_request = {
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

        for field in required_fields:
            invalid_request = base_request.copy()
            del invalid_request[field]

            response = client.post("/predict", json=invalid_request)
            assert response.status_code == 422, (
                f"Missing '{field}' should return 422"
            )

    def test_categorical_values_validation(self, client):
        """Categorical fields must validate allowed values."""
        base_request = {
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

        # Test invalid categorical values
        invalid_cases = [
            ("component", "invalid"),
            ("priority", "critical"),
            ("reporter_experience", "expert"),
            ("issue_complexity", "hard"),
        ]

        for field, invalid_value in invalid_cases:
            invalid_request = base_request.copy()
            invalid_request[field] = invalid_value

            response = client.post("/predict", json=invalid_request)
            assert response.status_code == 422, (
                f"Invalid {field}='{invalid_value}' should return 422"
            )

    def test_numeric_ranges_validation(self, client):
        """Numeric fields must validate ranges."""
        base_request = {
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

        # Test invalid numeric values
        invalid_cases = [
            ("lines_changed", -10),
            ("test_coverage", 1.5),
            ("test_coverage", -0.1),
            ("age_days", -1),
            ("num_comments", -5),
        ]

        for field, invalid_value in invalid_cases:
            invalid_request = base_request.copy()
            invalid_request[field] = invalid_value

            response = client.post("/predict", json=invalid_request)
            assert response.status_code == 422, (
                f"Invalid {field}={invalid_value} should return 422"
            )


class TestErrorHandlingContract:
    """Contract tests for error handling."""

    def test_error_response_format(self, client):
        """Error responses must have consistent format."""
        # Trigger validation error
        response = client.post("/predict", json={"invalid": "data"})

        assert response.status_code == 422

        # Error response should have detail field
        data = response.json()
        assert "detail" in data, "Error response must include 'detail'"

    def test_content_type_enforcement(self, client):
        """API must enforce JSON content type."""
        # Send form data instead of JSON
        response = client.post(
            "/predict",
            data="component=backend",
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        assert response.status_code == 422


class TestPredictionQualityContract:
    """Contract tests for prediction quality."""

    def test_high_confidence_predictions(self, client):
        """Predictions should have reasonable confidence."""
        # Create a request that should clearly be high severity
        high_severity_request = {
            "component": "backend",
            "priority": "high",
            "reporter_experience": "senior",
            "issue_complexity": "complex",
            "lines_changed": 300,
            "test_coverage": 0.65,
            "age_days": 1,
            "num_comments": 15,
            "has_stacktrace": 1
        }

        response = client.post("/predict", json=high_severity_request)
        assert response.status_code == 200

        data = response.json()
        probs = data["probabilities"]

        # Max probability should be >= 0.4 (model has some confidence)
        max_prob = max(probs.values())
        assert max_prob >= 0.4, (
            f"Maximum probability {max_prob} too low, model might be poorly trained"
        )

    def test_probability_consistency(self, client):
        """Same input should produce same output."""
        request = {
            "component": "database",
            "priority": "medium",
            "reporter_experience": "mid",
            "issue_complexity": "medium",
            "lines_changed": 100,
            "test_coverage": 0.82,
            "age_days": 7,
            "num_comments": 3,
            "has_stacktrace": 0
        }

        # Make same request twice
        response1 = client.post("/predict", json=request)
        response2 = client.post("/predict", json=request)

        assert response1.status_code == 200
        assert response2.status_code == 200

        data1 = response1.json()
        data2 = response2.json()

        # Predictions should be identical
        assert data1["prediction"] == data2["prediction"], (
            "Same input produced different predictions"
        )

        # Probabilities should be identical
        for severity in ["low", "medium", "high"]:
            assert abs(data1["probabilities"][severity] - data2["probabilities"][severity]) < 0.0001, (
                f"Probabilities differ for {severity}"
            )
