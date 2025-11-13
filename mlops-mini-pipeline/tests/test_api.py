"""Tests for FastAPI inference service."""

import pytest
from fastapi.testclient import TestClient

# Note: In actual usage, model should be trained first
# For tests, we'll handle the case where model might not exist


@pytest.fixture(scope="module")
def client():
    """Create test client."""
    # Import here to avoid issues if model doesn't exist
    try:
        from api.main import app
        return TestClient(app)
    except FileNotFoundError:
        pytest.skip("Model not trained yet - run 'make train' first")


class TestHealthEndpoint:
    """Tests for /health endpoint."""

    def test_health_returns_200(self, client):
        """Health check should return 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_schema(self, client):
        """Health response should match schema."""
        response = client.get("/health")
        data = response.json()

        assert "status" in data
        assert "model_loaded" in data
        assert "model_type" in data

        assert data["status"] == "healthy"
        assert isinstance(data["model_loaded"], bool)
        assert isinstance(data["model_type"], str)


class TestModelInfoEndpoint:
    """Tests for /model-info endpoint."""

    def test_model_info_returns_data(self, client):
        """Model info should return model metadata."""
        response = client.get("/model-info")

        # May return 404 if metadata not available
        if response.status_code == 404:
            pytest.skip("Model metadata not available")

        assert response.status_code == 200
        data = response.json()

        assert "model_type" in data
        assert "training_date" in data
        assert "metrics" in data
        assert "features" in data


class TestPredictEndpoint:
    """Tests for /predict endpoint."""

    @pytest.fixture
    def valid_request(self):
        """Create valid prediction request."""
        return {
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

    def test_predict_valid_request(self, client, valid_request):
        """Valid prediction request should succeed."""
        response = client.post("/predict", json=valid_request)

        assert response.status_code == 200

        data = response.json()
        assert "prediction" in data
        assert "probabilities" in data
        assert "model_version" in data
        assert "latency_ms" in data

        # Validate prediction
        assert data["prediction"] in ["low", "medium", "high"]

        # Validate probabilities
        probs = data["probabilities"]
        assert "low" in probs
        assert "medium" in probs
        assert "high" in probs

        # Probabilities should sum to ~1.0
        total_prob = sum(probs.values())
        assert 0.99 <= total_prob <= 1.01

    def test_predict_invalid_component(self, client, valid_request):
        """Invalid component should return 422."""
        invalid_request = valid_request.copy()
        invalid_request["component"] = "invalid"

        response = client.post("/predict", json=invalid_request)
        assert response.status_code == 422

    def test_predict_missing_field(self, client, valid_request):
        """Missing required field should return 422."""
        invalid_request = valid_request.copy()
        del invalid_request["component"]

        response = client.post("/predict", json=invalid_request)
        assert response.status_code == 422

    def test_predict_invalid_coverage(self, client, valid_request):
        """Invalid test coverage should return 422."""
        invalid_request = valid_request.copy()
        invalid_request["test_coverage"] = 1.5  # Out of range

        response = client.post("/predict", json=invalid_request)
        assert response.status_code == 422

    def test_predict_negative_lines(self, client, valid_request):
        """Negative lines changed should return 422."""
        invalid_request = valid_request.copy()
        invalid_request["lines_changed"] = -10

        response = client.post("/predict", json=invalid_request)
        assert response.status_code == 422


class TestErrorHandling:
    """Tests for error handling."""

    def test_404_for_unknown_endpoint(self, client):
        """Unknown endpoint should return 404."""
        response = client.get("/unknown")
        assert response.status_code == 404

    def test_method_not_allowed(self, client):
        """Wrong HTTP method should return 405."""
        response = client.get("/predict")
        assert response.status_code == 405
