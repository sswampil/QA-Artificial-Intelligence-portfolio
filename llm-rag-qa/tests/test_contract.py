"""Contract tests for API schemas, latency, and quality requirements."""

import time
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.config import settings


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


class TestResponseSchemaContract:
    """Contract tests for API response schemas."""

    def test_health_response_contract(self, client):
        """Health endpoint must return expected schema."""
        response = client.get("/health")
        assert response.status_code == 200

        data = response.json()

        # Required fields
        assert "status" in data, "Health response must include 'status'"
        assert "llm_provider" in data, "Health response must include 'llm_provider'"
        assert "vector_db_status" in data, "Health response must include 'vector_db_status'"
        assert "document_count" in data, "Health response must include 'document_count'"

        # Field types
        assert isinstance(data["status"], str), "status must be string"
        assert isinstance(data["llm_provider"], str), "llm_provider must be string"
        assert isinstance(data["vector_db_status"], str), "vector_db_status must be string"
        assert isinstance(data["document_count"], int), "document_count must be integer"

        # Field values
        assert data["status"] == "healthy", "status should be 'healthy'"
        assert data["document_count"] >= 0, "document_count must be non-negative"

    def test_ask_response_contract(self, client):
        """Ask endpoint must return expected schema when successful."""
        response = client.post(
            "/ask",
            json={"query": "What is unit testing?"}
        )

        # Skip if service unavailable (Ollama not running)
        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        assert response.status_code == 200

        data = response.json()

        # Required fields
        assert "answer" in data, "Response must include 'answer'"
        assert "citations" in data, "Response must include 'citations'"
        assert "latency_seconds" in data, "Response must include 'latency_seconds'"
        assert "model_used" in data, "Response must include 'model_used'"

        # Field types
        assert isinstance(data["answer"], str), "answer must be string"
        assert isinstance(data["citations"], list), "citations must be list"
        assert isinstance(data["latency_seconds"], (int, float)), "latency_seconds must be numeric"
        assert isinstance(data["model_used"], str), "model_used must be string"

        # Citation structure
        for citation in data["citations"]:
            assert "source" in citation, "Citation must include 'source'"
            assert "content" in citation, "Citation must include 'content'"
            assert "relevance_score" in citation, "Citation must include 'relevance_score'"

            assert isinstance(citation["source"], str), "Citation source must be string"
            assert isinstance(citation["content"], str), "Citation content must be string"
            assert isinstance(citation["relevance_score"], (int, float)), "Relevance score must be numeric"
            assert 0.0 <= citation["relevance_score"] <= 1.0, "Relevance score must be between 0 and 1"

    def test_error_response_contract(self, client):
        """Error responses must include detail field."""
        response = client.post("/ask", json={"query": ""})
        assert response.status_code in [400, 422]

        data = response.json()
        assert "detail" in data, "Error response must include 'detail'"


class TestLatencyContract:
    """Contract tests for response time requirements."""

    def test_health_endpoint_latency(self, client):
        """Health check must respond within 500ms."""
        start = time.time()
        response = client.get("/health")
        latency = time.time() - start

        assert response.status_code == 200
        assert latency < 0.5, f"Health check took {latency:.3f}s, expected < 0.5s"

    def test_ask_endpoint_latency(self, client):
        """Ask endpoint must respond within configured threshold."""
        start = time.time()
        response = client.post(
            "/ask",
            json={"query": "What is unit testing?"}
        )
        latency = time.time() - start

        # Skip if service unavailable
        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        assert response.status_code == 200

        # Check against configured threshold
        max_latency = settings.max_response_time_seconds
        assert latency < max_latency, (
            f"Response took {latency:.3f}s, expected < {max_latency}s"
        )

        # Also verify reported latency is accurate
        reported_latency = response.json()["latency_seconds"]
        assert abs(latency - reported_latency) < 0.5, (
            "Reported latency should be close to actual latency"
        )

    @pytest.mark.parametrize("query", [
        "What is TDD?",
        "What are the best practices for API testing?",
        "How should integration tests be structured?",
    ])
    def test_consistent_latency(self, client, query):
        """Latency should be consistent across different queries."""
        latencies = []

        for _ in range(3):
            start = time.time()
            response = client.post("/ask", json={"query": query})
            latency = time.time() - start

            if response.status_code == 500:
                pytest.skip("LLM service unavailable")

            assert response.status_code == 200
            latencies.append(latency)

        # Check variance is reasonable
        avg_latency = sum(latencies) / len(latencies)
        for latency in latencies:
            # Each latency should be within 50% of average
            assert abs(latency - avg_latency) / avg_latency < 0.5, (
                f"Latency variance too high: {latencies}"
            )


class TestCitationContract:
    """Contract tests for citation requirements."""

    def test_citations_not_empty(self, client):
        """Response must include non-empty citations."""
        response = client.post(
            "/ask",
            json={"query": "What are unit testing best practices?"}
        )

        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        assert response.status_code == 200

        data = response.json()
        citations = data["citations"]

        # Must have at least minimum required citations
        min_citations = settings.min_citation_count
        assert len(citations) >= min_citations, (
            f"Expected at least {min_citations} citation(s), got {len(citations)}"
        )

        # Citations must not be empty
        for citation in citations:
            assert citation["content"].strip(), "Citation content must not be empty"
            assert citation["source"].strip(), "Citation source must not be empty"

    def test_citations_relevance_scores(self, client):
        """Citations must have valid relevance scores."""
        response = client.post(
            "/ask",
            json={"query": "What is integration testing?"}
        )

        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        assert response.status_code == 200

        citations = response.json()["citations"]
        assert len(citations) > 0, "Must have citations"

        for citation in citations:
            score = citation["relevance_score"]
            assert 0.0 <= score <= 1.0, f"Relevance score {score} out of range [0, 1]"

        # Citations should be sorted by relevance (highest first)
        scores = [c["relevance_score"] for c in citations]
        assert scores == sorted(scores, reverse=True), "Citations should be sorted by relevance"

    def test_citation_sources_valid(self, client):
        """Citation sources must reference actual documents."""
        response = client.post(
            "/ask",
            json={"query": "What is TDD?"}
        )

        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        assert response.status_code == 200

        citations = response.json()["citations"]

        for citation in citations:
            source = citation["source"]
            # Source should look like a filename or document reference
            assert len(source) > 0, "Source must not be empty"
            # Should contain file extension or document identifier
            assert "." in source or "Document" in source, (
                f"Invalid source format: {source}"
            )


class TestAnswerQualityContract:
    """Contract tests for answer quality requirements."""

    def test_answer_not_empty(self, client):
        """Answer must not be empty."""
        response = client.post(
            "/ask",
            json={"query": "What is unit testing?"}
        )

        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        assert response.status_code == 200

        answer = response.json()["answer"]
        assert answer.strip(), "Answer must not be empty"
        assert len(answer) >= 10, "Answer should be substantive (>10 chars)"

    def test_answer_not_generic_refusal(self, client):
        """Answer should not be a generic refusal for valid questions."""
        response = client.post(
            "/ask",
            json={"query": "What are the benefits of TDD?"}
        )

        if response.status_code == 500:
            pytest.skip("LLM service unavailable")

        # Should succeed (not fail output validation)
        assert response.status_code == 200

        answer = response.json()["answer"].lower()

        # Very short refusals should have been caught by output validation
        if "don't know" in answer or "cannot answer" in answer:
            assert len(answer) > 50, (
                "Refusal answers should be detailed, not generic"
            )


class TestContentTypeContract:
    """Contract tests for HTTP headers and content types."""

    def test_health_content_type(self, client):
        """Health endpoint must return JSON content type."""
        response = client.get("/health")
        assert response.status_code == 200
        assert "application/json" in response.headers["content-type"]

    def test_ask_content_type(self, client):
        """Ask endpoint must return JSON content type."""
        response = client.post(
            "/ask",
            json={"query": "What is testing?"}
        )
        assert "application/json" in response.headers["content-type"]

    def test_ask_accepts_json_only(self, client):
        """Ask endpoint should handle non-JSON requests appropriately."""
        response = client.post(
            "/ask",
            data="query=What is testing?",
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        # Should return 422 for wrong content type
        assert response.status_code == 422
