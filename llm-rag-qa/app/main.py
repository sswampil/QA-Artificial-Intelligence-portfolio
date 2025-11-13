"""FastAPI application for RAG-based QA system."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

from app.config import settings
from app.models import QueryRequest, QueryResponse, HealthResponse, ErrorResponse
from app.guardrails import guardrails, GuardrailsError
from app.rag_engine import rag_engine

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context manager for startup/shutdown events."""
    logger.info("Starting RAG QA application...")
    logger.info(f"LLM Provider: {settings.llm_provider}")
    logger.info(f"Vector DB: ChromaDB at {settings.chroma_persist_dir}")
    logger.info(f"Documents loaded: {rag_engine.get_document_count()}")
    yield
    logger.info("Shutting down RAG QA application...")


app = FastAPI(
    title="LLM RAG QA API",
    description="Production-ready RAG application with QA-focused evals and guardrails",
    version="0.1.0",
    lifespan=lifespan
)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns service status and configuration information.
    """
    try:
        doc_count = rag_engine.get_document_count()
        vector_db_status = "healthy" if doc_count >= 0 else "unhealthy"
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        vector_db_status = "unhealthy"
        doc_count = 0

    return HealthResponse(
        status="healthy",
        llm_provider=settings.llm_provider,
        vector_db_status=vector_db_status,
        document_count=doc_count
    )


@app.post(
    "/ask",
    response_model=QueryResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    tags=["QA"]
)
async def ask_question(request: QueryRequest) -> QueryResponse:
    """
    Ask a question and get an answer with citations.

    The system will:
    1. Validate input using guardrails
    2. Retrieve relevant documents from the vector database
    3. Generate an answer using the LLM
    4. Validate output for safety and quality
    5. Return the answer with citations
    """
    try:
        # Input validation with guardrails
        is_valid, error_msg = guardrails.validate_input(request.query)
        if not is_valid:
            logger.warning(f"Input validation failed: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )

        # Process query through RAG pipeline
        logger.info(f"Processing query: {request.query[:100]}...")
        result = rag_engine.ask(request.query)

        # Output validation
        is_valid, error_msg = guardrails.validate_output(result["answer"])
        if not is_valid:
            logger.warning(f"Output validation failed: {error_msg}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Generated answer did not pass quality checks: {error_msg}"
            )

        # Build response
        response = QueryResponse(
            answer=result["answer"],
            citations=result["citations"],
            latency_seconds=result["latency_seconds"],
            model_used=result["model_used"]
        )

        logger.info(
            f"Query processed successfully in {result['latency_seconds']:.3f}s "
            f"with {len(result['citations'])} citations"
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing query: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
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
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
