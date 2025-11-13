"""Data preparation module for ML pipeline."""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from typing import Tuple
import joblib
import logging

from src.config import settings
from src.validation import BugDataValidator

logger = logging.getLogger(__name__)


class DataPreparator:
    """Data preparation and feature engineering."""

    def __init__(self):
        """Initialize data preparator."""
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_names = []
        self.validator = BugDataValidator()

    def load_and_validate(self, data_path: str) -> pd.DataFrame:
        """
        Load and validate dataset.

        Args:
            data_path: Path to CSV file

        Returns:
            Validated DataFrame
        """
        logger.info(f"Loading data from {data_path}")
        df = pd.read_csv(data_path)

        # Validate data
        is_valid, errors = self.validator.validate_dataframe(df)
        if not is_valid:
            raise ValueError(f"Data validation failed: {errors}")

        logger.info(f"Loaded and validated {len(df)} samples")
        return df

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create additional features.

        Args:
            df: Input DataFrame

        Returns:
            DataFrame with engineered features
        """
        if not settings.enable_feature_engineering:
            return df

        df = df.copy()

        # Interaction features
        df["priority_complexity"] = df["priority"] + "_" + df["issue_complexity"]

        # Numeric transformations
        df["log_lines_changed"] = np.log1p(df["lines_changed"])
        df["coverage_gap"] = 1.0 - df["test_coverage"]

        # Risk score (simple heuristic)
        df["risk_score"] = (
            (df["lines_changed"] / 100.0) *
            (1.0 - df["test_coverage"]) *
            (df["age_days"] / 10.0)
        )

        logger.info("Feature engineering completed")
        return df

    def prepare_features(self, df: pd.DataFrame, is_training: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare features for model training/inference.

        Args:
            df: Input DataFrame
            is_training: Whether this is training data

        Returns:
            Tuple of (X, y) arrays
        """
        df = df.copy()

        # Engineer features
        df = self.engineer_features(df)

        # Separate features and target
        target_col = "severity"
        feature_cols = [col for col in df.columns if col != target_col]

        # Encode categorical variables
        categorical_cols = df[feature_cols].select_dtypes(include=["object"]).columns

        for col in categorical_cols:
            if is_training:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col])
                self.label_encoders[col] = le
            else:
                if col in self.label_encoders:
                    # Handle unseen categories
                    le = self.label_encoders[col]
                    df[col] = df[col].map(lambda x: x if x in le.classes_ else le.classes_[0])
                    df[col] = le.transform(df[col])

        # Get feature matrix
        X = df[feature_cols].values
        self.feature_names = feature_cols.tolist()

        # Scale features
        if is_training:
            X = self.scaler.fit_transform(X)
        else:
            X = self.scaler.transform(X)

        # Encode target
        if target_col in df.columns:
            if is_training:
                target_le = LabelEncoder()
                y = target_le.fit_transform(df[target_col])
                self.label_encoders[target_col] = target_le
            else:
                y = self.label_encoders[target_col].transform(df[target_col])
        else:
            y = None

        return X, y

    def split_data(
        self,
        X: np.ndarray,
        y: np.ndarray,
        test_size: float = 0.2
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Split data into train and test sets.

        Args:
            X: Feature matrix
            y: Target vector
            test_size: Proportion of test set

        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=test_size,
            random_state=settings.random_seed,
            stratify=y
        )

        logger.info(f"Split data: {len(X_train)} train, {len(X_test)} test samples")
        return X_train, X_test, y_train, y_test

    def save_preprocessors(self, output_path: str) -> None:
        """
        Save label encoders and scaler.

        Args:
            output_path: Directory to save preprocessors
        """
        import os
        os.makedirs(output_path, exist_ok=True)

        joblib.dump(self.label_encoders, f"{output_path}/label_encoders.pkl")
        joblib.dump(self.scaler, f"{output_path}/scaler.pkl")
        joblib.dump(self.feature_names, f"{output_path}/feature_names.pkl")

        logger.info(f"Saved preprocessors to {output_path}")

    def load_preprocessors(self, input_path: str) -> None:
        """
        Load label encoders and scaler.

        Args:
            input_path: Directory containing preprocessors
        """
        self.label_encoders = joblib.load(f"{input_path}/label_encoders.pkl")
        self.scaler = joblib.load(f"{input_path}/scaler.pkl")
        self.feature_names = joblib.load(f"{input_path}/feature_names.pkl")

        logger.info(f"Loaded preprocessors from {input_path}")
