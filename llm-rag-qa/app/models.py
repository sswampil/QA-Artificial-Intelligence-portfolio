"""Pydantic models for request/response validation."""

from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class QueryRequest(BaseModel):
    """Request model for /ask endpoint."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="The question to ask the RAG system",
        examples=["What are the best practices for unit testing?"]
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        """Validate and sanitize query input."""
        v = v.strip()
        if not v:
            raise ValueError("Query cannot be empty or whitespace only")
        return v


class Citation(BaseModel):
    """Citation information for a retrieved document."""

    source: str = Field(..., description="Source document name")
    content: str = Field(..., description="Relevant excerpt from the document")
    relevance_score: float = Field(
        ..., ge=0.0, le=1.0, description="Relevance score (0-1)"
    )


class QueryResponse(BaseModel):
    """Response model for /ask endpoint."""

    answer: str = Field(..., description="Generated answer to the query")
    citations: List[Citation] = Field(
        default_factory=list, description="Supporting citations"
    )
    latency_seconds: float = Field(
        ..., ge=0.0, description="Response time in seconds"
    )
    model_used: str = Field(..., description="LLM model that generated the answer")


class HealthResponse(BaseModel):
    """Response model for /health endpoint."""

    status: str = Field(..., description="Service health status")
    llm_provider: str = Field(..., description="Configured LLM provider")
    vector_db_status: str = Field(..., description="Vector database status")
    document_count: int = Field(..., ge=0, description="Number of ingested documents")


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Additional error details")
