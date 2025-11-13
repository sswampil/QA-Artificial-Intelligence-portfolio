"""Configuration management for MLOps pipeline."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # MLflow Configuration
    mlflow_tracking_uri: str = "http://localhost:5000"
    mlflow_experiment_name: str = "bug-severity-classifier"

    # Model Configuration
    model_type: str = "lightgbm"
    random_seed: int = 42

    # Quality Gates
    min_auc_threshold: float = 0.80
    min_accuracy_threshold: float = 0.75
    min_f1_threshold: float = 0.70

    # Data Paths
    data_path: str = "data/sample_data.csv"
    model_path: str = "models/"
    baseline_model_path: str = "models/baseline_model.pkl"

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8001
    log_level: str = "INFO"

    # Feature Configuration
    enable_feature_engineering: bool = True
    max_features: int = 50

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()
