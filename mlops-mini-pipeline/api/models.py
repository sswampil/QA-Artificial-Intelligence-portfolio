"""Pydantic models for API requests and responses."""

from typing import Literal, Dict, Any
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    """Request model for /predict endpoint."""

    component: Literal["ui", "backend", "database", "api"] = Field(
        ...,
        description="Software component",
        examples=["backend"]
    )
    priority: Literal["low", "medium", "high"] = Field(
        ...,
        description="Bug priority",
        examples=["high"]
    )
    reporter_experience: Literal["junior", "mid", "senior"] = Field(
        ...,
        description="Reporter experience level",
        examples=["senior"]
    )
    issue_complexity: Literal["simple", "medium", "complex"] = Field(
        ...,
        description="Issue complexity",
        examples=["complex"]
    )
    lines_changed: int = Field(
        ...,
        ge=0,
        le=10000,
        description="Number of lines changed",
        examples=[250]
    )
    test_coverage: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Test coverage (0-1)",
        examples=[0.85]
    )
    age_days: int = Field(
        ...,
        ge=0,
        le=365,
        description="Issue age in days",
        examples=[2]
    )
    num_comments: int = Field(
        ...,
        ge=0,
        description="Number of comments",
        examples=[5]
    )
    has_stacktrace: Literal[0, 1] = Field(
        ...,
        description="Has stacktrace (0 or 1)",
        examples=[1]
    )


class PredictionResponse(BaseModel):
    """Response model for /predict endpoint."""

    prediction: Literal["low", "medium", "high"] = Field(
        ...,
        description="Predicted bug severity"
    )
    probabilities: Dict[str, float] = Field(
        ...,
        description="Class probabilities"
    )
    model_version: str = Field(
        ...,
        description="Model version used"
    )
    latency_ms: float = Field(
        ...,
        ge=0.0,
        description="Prediction latency in milliseconds"
    )


class HealthResponse(BaseModel):
    """Response model for /health endpoint."""

    status: str = Field(..., description="Service health status")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    model_type: str = Field(..., description="Type of model")


class ModelInfoResponse(BaseModel):
    """Response model for /model-info endpoint."""

    model_type: str = Field(..., description="Type of model")
    training_date: str = Field(..., description="Model training date")
    metrics: Dict[str, float] = Field(..., description="Model performance metrics")
    features: Dict[str, Any] = Field(..., description="Feature information")


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str = Field(..., description="Error message")
    detail: str = Field(None, description="Additional error details")
