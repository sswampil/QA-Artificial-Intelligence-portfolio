"""Tests for ML pipeline components."""

import pytest
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score

from src.data_prep import DataPreparator
from src.validation import BugDataValidator
from src.train import ModelTrainer
from src.evaluate import ModelEvaluator
from src.config import settings


class TestDataValidation:
    """Tests for data validation."""

    def test_bug_data_validator_valid_data(self):
        """Valid data should pass validation."""
        validator = BugDataValidator()

        # Create valid sample data
        df = pd.DataFrame({
            "component": ["ui", "backend"],
            "priority": ["high", "medium"],
            "reporter_experience": ["senior", "mid"],
            "issue_complexity": ["complex", "medium"],
            "lines_changed": [250, 100],
            "test_coverage": [0.85, 0.90],
            "age_days": [2, 5],
            "num_comments": [5, 3],
            "has_stacktrace": [1, 0],
            "severity": ["high", "medium"]
        })

        is_valid, errors = validator.validate_dataframe(df)
        assert is_valid, f"Validation failed: {errors}"
        assert len(errors) == 0

    def test_bug_data_validator_missing_columns(self):
        """Missing columns should fail validation."""
        validator = BugDataValidator()

        # Create data with missing columns
        df = pd.DataFrame({
            "component": ["ui"],
            "priority": ["high"]
        })

        is_valid, errors = validator.validate_dataframe(df)
        assert not is_valid
        assert len(errors) > 0
        assert "missing" in errors[0].lower()

    def test_bug_data_validator_invalid_values(self):
        """Invalid categorical values should fail validation."""
        validator = BugDataValidator()

        # Create data with invalid values
        df = pd.DataFrame({
            "component": ["invalid_component"],
            "priority": ["high"],
            "reporter_experience": ["senior"],
            "issue_complexity": ["complex"],
            "lines_changed": [250],
            "test_coverage": [0.85],
            "age_days": [2],
            "num_comments": [5],
            "has_stacktrace": [1],
            "severity": ["high"]
        })

        is_valid, errors = validator.validate_dataframe(df)
        assert not is_valid
        assert any("invalid" in err.lower() for err in errors)

    def test_single_record_validation(self):
        """Valid single record should pass validation."""
        validator = BugDataValidator()

        record = {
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

        is_valid, error = validator.validate_single_record(record)
        assert is_valid, f"Validation failed: {error}"


class TestDataPreparation:
    """Tests for data preparation."""

    @pytest.fixture
    def sample_data(self):
        """Create sample dataset."""
        return pd.DataFrame({
            "component": ["ui", "backend", "database", "api"] * 5,
            "priority": ["high", "medium", "low"] * 6 + ["high", "medium"],
            "reporter_experience": ["senior", "mid", "junior"] * 6 + ["senior", "mid"],
            "issue_complexity": ["complex", "medium", "simple"] * 6 + ["complex", "medium"],
            "lines_changed": np.random.randint(10, 300, 20),
            "test_coverage": np.random.uniform(0.6, 0.95, 20),
            "age_days": np.random.randint(1, 30, 20),
            "num_comments": np.random.randint(0, 10, 20),
            "has_stacktrace": np.random.randint(0, 2, 20),
            "severity": ["high"] * 7 + ["medium"] * 7 + ["low"] * 6
        })

    def test_data_prep_load_and_validate(self, sample_data, tmp_path):
        """Data loading and validation should work."""
        # Save sample data
        data_file = tmp_path / "test_data.csv"
        sample_data.to_csv(data_file, index=False)

        # Load and validate
        data_prep = DataPreparator()
        df = data_prep.load_and_validate(str(data_file))

        assert len(df) == len(sample_data)
        assert df.columns.tolist() == sample_data.columns.tolist()

    def test_feature_engineering(self, sample_data):
        """Feature engineering should create additional features."""
        data_prep = DataPreparator()
        df_engineered = data_prep.engineer_features(sample_data)

        # Check new features exist
        assert "log_lines_changed" in df_engineered.columns
        assert "coverage_gap" in df_engineered.columns
        assert "risk_score" in df_engineered.columns

    def test_prepare_features(self, sample_data):
        """Feature preparation should produce valid arrays."""
        data_prep = DataPreparator()
        X, y = data_prep.prepare_features(sample_data, is_training=True)

        assert X.shape[0] == len(sample_data)
        assert y.shape[0] == len(sample_data)
        assert len(data_prep.feature_names) > 0

    def test_data_split(self, sample_data):
        """Data splitting should create train/test sets."""
        data_prep = DataPreparator()
        X, y = data_prep.prepare_features(sample_data, is_training=True)
        X_train, X_test, y_train, y_test = data_prep.split_data(X, y, test_size=0.2)

        assert len(X_train) + len(X_test) == len(X)
        assert len(y_train) + len(y_test) == len(y)
        assert len(X_test) > 0


class TestModelTraining:
    """Tests for model training."""

    @pytest.fixture
    def sample_train_data(self):
        """Create sample training data."""
        np.random.seed(42)
        X_train = np.random.randn(100, 10)
        y_train = np.random.randint(0, 3, 100)
        X_test = np.random.randn(20, 10)
        y_test = np.random.randint(0, 3, 20)
        return X_train, X_test, y_train, y_test

    def test_model_creation(self):
        """Model creation should work for configured type."""
        trainer = ModelTrainer()
        model = trainer.create_model()

        assert model is not None
        assert hasattr(model, "fit")
        assert hasattr(model, "predict")

    def test_model_training(self, sample_train_data):
        """Model training should complete successfully."""
        X_train, X_test, y_train, y_test = sample_train_data

        trainer = ModelTrainer()
        model = trainer.create_model()
        model.fit(X_train, y_train)

        # Should be able to make predictions
        predictions = model.predict(X_test)
        assert len(predictions) == len(X_test)

    def test_model_save_load(self, sample_train_data, tmp_path):
        """Model should be saveable and loadable."""
        X_train, _, y_train, _ = sample_train_data

        # Train and save model
        trainer = ModelTrainer()
        model = trainer.create_model()
        model.fit(X_train, y_train)

        model_path = tmp_path / "test_model.pkl"
        trainer.save_model(model, str(model_path))

        # Load model
        loaded_model = trainer.load_model(str(model_path))

        # Should produce same predictions
        original_pred = model.predict(X_train[:5])
        loaded_pred = loaded_model.predict(X_train[:5])
        assert np.array_equal(original_pred, loaded_pred)


class TestModelEvaluation:
    """Tests for model evaluation."""

    @pytest.fixture
    def sample_predictions(self):
        """Create sample predictions."""
        np.random.seed(42)
        y_true = np.array([0, 0, 1, 1, 2, 2, 0, 1, 2, 0])
        y_pred = np.array([0, 1, 1, 1, 2, 2, 0, 1, 2, 0])
        y_prob = np.random.rand(10, 3)
        # Normalize probabilities
        y_prob = y_prob / y_prob.sum(axis=1, keepdims=True)
        return y_true, y_pred, y_prob

    def test_calculate_metrics(self, sample_predictions):
        """Metric calculation should produce valid metrics."""
        y_true, y_pred, y_prob = sample_predictions

        evaluator = ModelEvaluator()
        metrics = evaluator.calculate_metrics(y_true, y_pred, y_prob)

        # Check required metrics exist
        assert "accuracy" in metrics
        assert "precision" in metrics
        assert "recall" in metrics
        assert "f1" in metrics
        assert "auc" in metrics

        # Check metric ranges
        assert 0.0 <= metrics["accuracy"] <= 1.0
        assert 0.0 <= metrics["f1"] <= 1.0

    def test_quality_gates_pass(self):
        """High-quality metrics should pass quality gates."""
        evaluator = ModelEvaluator()

        # Create metrics that should pass
        metrics = {
            "accuracy": 0.90,
            "f1": 0.85,
            "auc": 0.92
        }

        passes, failures = evaluator.check_quality_gates(metrics)
        assert passes
        assert len(failures) == 0

    def test_quality_gates_fail(self):
        """Low-quality metrics should fail quality gates."""
        evaluator = ModelEvaluator()

        # Create metrics that should fail
        metrics = {
            "accuracy": 0.60,
            "f1": 0.55,
            "auc": 0.65
        }

        passes, failures = evaluator.check_quality_gates(metrics)
        assert not passes
        assert len(failures) > 0

    def test_compare_to_baseline(self):
        """Baseline comparison should calculate improvements."""
        evaluator = ModelEvaluator()

        current = {"accuracy": 0.85, "f1": 0.80, "auc": 0.88}
        baseline = {"accuracy": 0.80, "f1": 0.75, "auc": 0.82}

        improvements = evaluator.compare_to_baseline(current, baseline)

        assert "accuracy_improvement" in improvements
        assert improvements["accuracy_improvement"] == 0.05
        assert improvements["f1_improvement"] == 0.05
        assert improvements["auc_improvement"] == 0.06


class TestEndToEnd:
    """End-to-end pipeline tests."""

    def test_full_pipeline_smoke_test(self):
        """Full pipeline should run without errors."""
        # This is a smoke test - just checks that all components work together
        # Uses the actual sample data

        data_prep = DataPreparator()

        try:
            # Load data
            df = data_prep.load_and_validate(settings.data_path)

            # Prepare features
            X, y = data_prep.prepare_features(df, is_training=True)

            # Split data
            X_train, X_test, y_train, y_test = data_prep.split_data(X, y, test_size=0.3)

            # Train model
            trainer = ModelTrainer()
            model = trainer.create_model()
            model.fit(X_train, y_train)

            # Evaluate
            evaluator = ModelEvaluator()
            y_pred = model.predict(X_test)
            y_prob = model.predict_proba(X_test)

            metrics = evaluator.calculate_metrics(y_test, y_pred, y_prob)

            # Basic assertions
            assert metrics["accuracy"] > 0.5  # Better than random
            assert 0.0 <= metrics["auc"] <= 1.0

        except Exception as e:
            pytest.fail(f"Full pipeline failed: {e}")
