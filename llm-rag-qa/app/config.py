"""Configuration management for the RAG application."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Configuration
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"
    openai_api_key: str = ""
    openai_model: str = "gpt-3.5-turbo"

    # ChromaDB Configuration
    chroma_persist_dir: str = "./chroma_db"
    chroma_collection_name: str = "qa_docs"

    # Embedding Model
    embedding_model: str = "all-MiniLM-L6-v2"

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"

    # Guardrails Configuration
    max_query_length: int = 500
    enable_toxicity_filter: bool = True
    enable_prompt_injection_detection: bool = True

    # Performance Thresholds
    max_response_time_seconds: float = 2.0
    min_citation_count: int = 1

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()
