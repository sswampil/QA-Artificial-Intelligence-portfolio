"""FastAPI inference service for bug severity prediction."""

import logging
import time
import json
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any
import pandas as pd
import numpy as np

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.models import (
    PredictionRequest,
    PredictionResponse,
    HealthResponse,
    ModelInfoResponse,
    ErrorResponse
)
from src.config import settings
from src.train import ModelTrainer
from src.data_prep import DataPreparator

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Global variables for model and preprocessors
model: Any = None
data_prep: DataPreparator = None
model_metadata: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context manager for startup/shutdown events."""
    global model, data_prep, model_metadata

    logger.info("Starting inference service...")

    # Load model and preprocessors
    try:
        trainer = ModelTrainer()
        data_prep = DataPreparator()

        model_file = f"{settings.model_path}/model.pkl"
        if not os.path.exists(model_file):
            logger.error(f"Model file not found: {model_file}")
            logger.error("Please train a model first using: make train")
            raise FileNotFoundError(f"Model not found at {model_file}")

        model = trainer.load_model(model_file)
        data_prep.load_preprocessors(settings.model_path)

        # Load model metadata
        metadata_file = f"{settings.model_path}/model_card_data.json"
        if os.path.exists(metadata_file):
            with open(metadata_file, "r") as f:
                model_metadata = json.load(f)

        logger.info("Model and preprocessors loaded successfully")
        logger.info(f"Model type: {settings.model_type}")

    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise

    yield

    logger.info("Shutting down inference service...")


app = FastAPI(
    title="Bug Severity Prediction API",
    description="MLOps pipeline for predicting software bug severity",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns service status and model information.
    """
    return HealthResponse(
        status="healthy",
        model_loaded=model is not None,
        model_type=settings.model_type
    )


@app.get("/model-info", response_model=ModelInfoResponse, tags=["Model"])
async def get_model_info() -> ModelInfoResponse:
    """
    Get model information and metadata.

    Returns model type, training date, metrics, and feature information.
    """
    if not model_metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Model metadata not available"
        )

    return ModelInfoResponse(
        model_type=model_metadata["model_info"]["model_type"],
        training_date=model_metadata["model_info"]["training_date"],
        metrics=model_metadata["performance_metrics"],
        features=model_metadata["features"]
    )


@app.post(
    "/predict",
    response_model=PredictionResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    tags=["Prediction"]
)
async def predict(request: PredictionRequest) -> PredictionResponse:
    """
    Predict bug severity based on input features.

    The model predicts whether a bug is low, medium, or high severity
    based on component, priority, complexity, test coverage, and other factors.
    """
    if model is None or data_prep is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model not loaded"
        )

    start_time = time.time()

    try:
        # Convert request to DataFrame
        input_dict = request.model_dump()
        df = pd.DataFrame([input_dict])

        # Prepare features (without target)
        X, _ = data_prep.prepare_features(df, is_training=False)

        # Make prediction
        prediction_idx = model.predict(X)[0]
        probabilities = model.predict_proba(X)[0]

        # Decode prediction
        target_encoder = data_prep.label_encoders.get("severity")
        if target_encoder is None:
            raise ValueError("Target encoder not found")

        prediction_label = target_encoder.inverse_transform([prediction_idx])[0]

        # Build probability dictionary
        prob_dict = {
            label: float(prob)
            for label, prob in zip(target_encoder.classes_, probabilities)
        }

        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000

        # Build response
        response = PredictionResponse(
            prediction=prediction_label,
            probabilities=prob_dict,
            model_version=model_metadata.get("model_info", {}).get("version", "unknown"),
            latency_ms=round(latency_ms, 2)
        )

        logger.info(
            f"Prediction: {prediction_label} (latency: {latency_ms:.2f}ms)"
        )

        return response

    except Exception as e:
        logger.error(f"Prediction error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error", "detail": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
