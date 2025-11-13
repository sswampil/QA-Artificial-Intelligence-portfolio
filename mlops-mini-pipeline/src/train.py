"""Model training module with MLflow integration."""

import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestClassifier
from lightgbm import LGBMClassifier
import numpy as np
import logging
from datetime import datetime
from typing import Tuple, Any
import joblib

from src.config import settings
from src.data_prep import DataPreparator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelTrainer:
    """Model training with MLflow tracking."""

    def __init__(self):
        """Initialize trainer with MLflow setup."""
        mlflow.set_tracking_uri(settings.mlflow_tracking_uri)
        mlflow.set_experiment(settings.mlflow_experiment_name)

    def create_model(self) -> Any:
        """
        Create model based on configuration.

        Returns:
            Initialized model
        """
        if settings.model_type == "lightgbm":
            model = LGBMClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=settings.random_seed,
                verbose=-1
            )
        elif settings.model_type == "random_forest":
            model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=settings.random_seed,
                n_jobs=-1
            )
        else:
            raise ValueError(f"Unknown model type: {settings.model_type}")

        logger.info(f"Created {settings.model_type} model")
        return model

    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray
    ) -> Tuple[Any, str]:
        """
        Train model with MLflow tracking.

        Args:
            X_train: Training features
            y_train: Training labels
            X_test: Test features
            y_test: Test labels

        Returns:
            Tuple of (trained_model, run_id)
        """
        with mlflow.start_run() as run:
            # Log parameters
            mlflow.log_param("model_type", settings.model_type)
            mlflow.log_param("random_seed", settings.random_seed)
            mlflow.log_param("train_samples", len(X_train))
            mlflow.log_param("test_samples", len(X_test))
            mlflow.log_param("n_features", X_train.shape[1])
            mlflow.log_param("training_date", datetime.now().isoformat())

            # Create and train model
            model = self.create_model()

            logger.info("Training model...")
            model.fit(X_train, y_train)

            # Get predictions for logging
            y_train_pred = model.predict(X_train)
            y_test_pred = model.predict(X_test)

            # Calculate basic metrics
            from sklearn.metrics import accuracy_score
            train_acc = accuracy_score(y_train, y_train_pred)
            test_acc = accuracy_score(y_test, y_test_pred)

            mlflow.log_metric("train_accuracy", train_acc)
            mlflow.log_metric("test_accuracy", test_acc)

            logger.info(f"Training complete. Train acc: {train_acc:.4f}, Test acc: {test_acc:.4f}")

            # Log model
            mlflow.sklearn.log_model(model, "model")

            # Log feature importance if available
            if hasattr(model, "feature_importances_"):
                feature_importance = dict(enumerate(model.feature_importances_))
                mlflow.log_dict(feature_importance, "feature_importance.json")

            run_id = run.info.run_id
            logger.info(f"MLflow run ID: {run_id}")

            return model, run_id

    def save_model(self, model: Any, output_path: str) -> None:
        """
        Save model to disk.

        Args:
            model: Trained model
            output_path: Path to save model
        """
        import os
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        joblib.dump(model, output_path)
        logger.info(f"Model saved to {output_path}")

    def load_model(self, model_path: str) -> Any:
        """
        Load model from disk.

        Args:
            model_path: Path to model file

        Returns:
            Loaded model
        """
        model = joblib.load(model_path)
        logger.info(f"Model loaded from {model_path}")
        return model


def main():
    """Main training pipeline."""
    logger.info("=" * 60)
    logger.info("Starting model training pipeline")
    logger.info("=" * 60)

    # Initialize components
    data_prep = DataPreparator()
    trainer = ModelTrainer()

    # Load and prepare data
    logger.info(f"Loading data from {settings.data_path}")
    df = data_prep.load_and_validate(settings.data_path)

    # Prepare features
    X, y = data_prep.prepare_features(df, is_training=True)

    # Split data
    X_train, X_test, y_train, y_test = data_prep.split_data(X, y)

    # Train model
    model, run_id = trainer.train(X_train, y_train, X_test, y_test)

    # Save model and preprocessors
    import os
    os.makedirs(settings.model_path, exist_ok=True)
    trainer.save_model(model, f"{settings.model_path}/model.pkl")
    data_prep.save_preprocessors(settings.model_path)

    logger.info("=" * 60)
    logger.info("Training pipeline completed successfully!")
    logger.info(f"MLflow run ID: {run_id}")
    logger.info(f"Model saved to: {settings.model_path}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
