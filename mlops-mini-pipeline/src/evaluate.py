"""Model evaluation module with quality gating."""

import mlflow
import numpy as np
import logging
from typing import Dict, Any, Tuple
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    roc_auc_score,
    confusion_matrix,
    classification_report
)
import json

from src.config import settings
from src.data_prep import DataPreparator
from src.train import ModelTrainer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelEvaluator:
    """Model evaluation with quality gates."""

    def __init__(self):
        """Initialize evaluator."""
        self.metrics = {}

    def calculate_metrics(
        self,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        y_prob: np.ndarray = None
    ) -> Dict[str, float]:
        """
        Calculate comprehensive evaluation metrics.

        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_prob: Prediction probabilities (optional)

        Returns:
            Dictionary of metrics
        """
        metrics = {}

        # Basic metrics
        metrics["accuracy"] = accuracy_score(y_true, y_pred)

        # Per-class metrics
        precision, recall, f1, support = precision_recall_fscore_support(
            y_true, y_pred, average="weighted"
        )
        metrics["precision"] = precision
        metrics["recall"] = recall
        metrics["f1"] = f1

        # Macro averages
        precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
            y_true, y_pred, average="macro"
        )
        metrics["precision_macro"] = precision_macro
        metrics["recall_macro"] = recall_macro
        metrics["f1_macro"] = f1_macro

        # AUC (if probabilities available)
        if y_prob is not None:
            try:
                # One-vs-Rest AUC for multiclass
                metrics["auc"] = roc_auc_score(
                    y_true, y_prob, multi_class="ovr", average="weighted"
                )
            except Exception as e:
                logger.warning(f"Could not calculate AUC: {e}")
                metrics["auc"] = 0.0
        else:
            metrics["auc"] = 0.0

        self.metrics = metrics
        return metrics

    def check_quality_gates(self, metrics: Dict[str, float]) -> Tuple[bool, list[str]]:
        """
        Check if model meets quality gate thresholds.

        Args:
            metrics: Dictionary of evaluation metrics

        Returns:
            Tuple of (passes_gates, failure_reasons)
        """
        failures = []

        # AUC gate
        if metrics["auc"] < settings.min_auc_threshold:
            failures.append(
                f"AUC {metrics['auc']:.4f} below threshold {settings.min_auc_threshold}"
            )

        # Accuracy gate
        if metrics["accuracy"] < settings.min_accuracy_threshold:
            failures.append(
                f"Accuracy {metrics['accuracy']:.4f} below threshold {settings.min_accuracy_threshold}"
            )

        # F1 gate
        if metrics["f1"] < settings.min_f1_threshold:
            failures.append(
                f"F1 {metrics['f1']:.4f} below threshold {settings.min_f1_threshold}"
            )

        passes = len(failures) == 0
        return passes, failures

    def compare_to_baseline(
        self,
        current_metrics: Dict[str, float],
        baseline_metrics: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Compare current model to baseline.

        Args:
            current_metrics: Metrics from current model
            baseline_metrics: Metrics from baseline model

        Returns:
            Dictionary of metric improvements
        """
        improvements = {}
        for metric in ["accuracy", "f1", "auc"]:
            if metric in current_metrics and metric in baseline_metrics:
                improvements[f"{metric}_improvement"] = (
                    current_metrics[metric] - baseline_metrics[metric]
                )
        return improvements

    def evaluate_model(
        self,
        model: Any,
        X_test: np.ndarray,
        y_test: np.ndarray,
        log_to_mlflow: bool = True
    ) -> Dict[str, float]:
        """
        Evaluate model and log metrics.

        Args:
            model: Trained model
            X_test: Test features
            y_test: Test labels
            log_to_mlflow: Whether to log to MLflow

        Returns:
            Dictionary of metrics
        """
        logger.info("Evaluating model...")

        # Get predictions
        y_pred = model.predict(X_test)

        # Get probabilities if available
        try:
            y_prob = model.predict_proba(X_test)
        except Exception:
            y_prob = None

        # Calculate metrics
        metrics = self.calculate_metrics(y_test, y_pred, y_prob)

        # Log metrics
        logger.info("\nEvaluation Metrics:")
        logger.info("-" * 40)
        for name, value in metrics.items():
            logger.info(f"  {name:20s}: {value:.4f}")
        logger.info("-" * 40)

        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        logger.info(f"\nConfusion Matrix:\n{cm}")

        # Classification report
        logger.info(f"\nClassification Report:")
        logger.info(classification_report(y_test, y_pred))

        # Log to MLflow
        if log_to_mlflow:
            with mlflow.start_run() as run:
                for name, value in metrics.items():
                    mlflow.log_metric(name, value)

                # Log confusion matrix as artifact
                import matplotlib.pyplot as plt
                import seaborn as sns

                plt.figure(figsize=(8, 6))
                sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
                plt.title('Confusion Matrix')
                plt.ylabel('True Label')
                plt.xlabel('Predicted Label')
                plt.savefig('confusion_matrix.png')
                mlflow.log_artifact('confusion_matrix.png')
                plt.close()

        return metrics

    def generate_model_card_data(
        self,
        metrics: Dict[str, float],
        model_type: str,
        feature_names: list[str]
    ) -> Dict[str, Any]:
        """
        Generate data for model card.

        Args:
            metrics: Evaluation metrics
            model_type: Type of model
            feature_names: List of feature names

        Returns:
            Dictionary with model card data
        """
        from datetime import datetime

        return {
            "model_info": {
                "model_type": model_type,
                "training_date": datetime.now().isoformat(),
                "version": "1.0"
            },
            "performance_metrics": metrics,
            "features": {
                "count": len(feature_names),
                "names": feature_names
            },
            "quality_gates": {
                "min_auc": settings.min_auc_threshold,
                "min_accuracy": settings.min_accuracy_threshold,
                "min_f1": settings.min_f1_threshold
            }
        }


def main():
    """Main evaluation pipeline."""
    logger.info("=" * 60)
    logger.info("Starting model evaluation pipeline")
    logger.info("=" * 60)

    # Initialize components
    data_prep = DataPreparator()
    trainer = ModelTrainer()
    evaluator = ModelEvaluator()

    # Load data
    logger.info(f"Loading data from {settings.data_path}")
    df = data_prep.load_and_validate(settings.data_path)

    # Prepare features
    X, y = data_prep.prepare_features(df, is_training=True)
    X_train, X_test, y_train, y_test = data_prep.split_data(X, y)

    # Load or train model
    import os
    model_file = f"{settings.model_path}/model.pkl"

    if os.path.exists(model_file):
        logger.info(f"Loading existing model from {model_file}")
        model = trainer.load_model(model_file)
        data_prep.load_preprocessors(settings.model_path)
    else:
        logger.info("No existing model found. Training new model...")
        model, _ = trainer.train(X_train, y_train, X_test, y_test)
        trainer.save_model(model, model_file)
        data_prep.save_preprocessors(settings.model_path)

    # Evaluate model
    metrics = evaluator.evaluate_model(model, X_test, y_test, log_to_mlflow=True)

    # Check quality gates
    passes, failures = evaluator.check_quality_gates(metrics)

    logger.info("\n" + "=" * 60)
    logger.info("Quality Gate Check")
    logger.info("=" * 60)
    if passes:
        logger.info("✓ All quality gates PASSED")
    else:
        logger.error("✗ Quality gates FAILED:")
        for failure in failures:
            logger.error(f"  - {failure}")

    # Save metrics
    metrics_file = f"{settings.model_path}/metrics.json"
    with open(metrics_file, "w") as f:
        json.dump(metrics, f, indent=2)
    logger.info(f"\nMetrics saved to {metrics_file}")

    # Generate model card data
    model_card_data = evaluator.generate_model_card_data(
        metrics,
        settings.model_type,
        data_prep.feature_names
    )
    card_file = f"{settings.model_path}/model_card_data.json"
    with open(card_file, "w") as f:
        json.dump(model_card_data, f, indent=2)
    logger.info(f"Model card data saved to {card_file}")

    logger.info("=" * 60)
    logger.info("Evaluation pipeline completed!")
    logger.info("=" * 60)

    # Exit with error code if quality gates failed
    if not passes:
        exit(1)


if __name__ == "__main__":
    main()
