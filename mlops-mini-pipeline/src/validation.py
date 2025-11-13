"""Data validation module using Pydantic."""

from typing import Literal
from pydantic import BaseModel, Field, field_validator
import pandas as pd


class BugFeatures(BaseModel):
    """Schema for bug features."""

    component: Literal["ui", "backend", "database", "api"] = Field(
        ..., description="Software component where bug was found"
    )
    priority: Literal["low", "medium", "high"] = Field(
        ..., description="Bug priority level"
    )
    reporter_experience: Literal["junior", "mid", "senior"] = Field(
        ..., description="Experience level of bug reporter"
    )
    issue_complexity: Literal["simple", "medium", "complex"] = Field(
        ..., description="Complexity of the issue"
    )
    lines_changed: int = Field(..., ge=0, le=10000, description="Number of lines changed")
    test_coverage: float = Field(..., ge=0.0, le=1.0, description="Test coverage percentage")
    age_days: int = Field(..., ge=0, le=365, description="Age of issue in days")
    num_comments: int = Field(..., ge=0, description="Number of comments on the issue")
    has_stacktrace: Literal[0, 1] = Field(
        ..., description="Whether bug report includes a stacktrace"
    )

    @field_validator("test_coverage")
    @classmethod
    def validate_coverage(cls, v: float) -> float:
        """Ensure test coverage is in valid range."""
        if not 0.0 <= v <= 1.0:
            raise ValueError("Test coverage must be between 0 and 1")
        return v


class BugDataValidator:
    """Validator for bug dataset."""

    def __init__(self):
        """Initialize validator."""
        self.required_columns = [
            "component",
            "priority",
            "reporter_experience",
            "issue_complexity",
            "lines_changed",
            "test_coverage",
            "age_days",
            "num_comments",
            "has_stacktrace",
            "severity"
        ]

    def validate_dataframe(self, df: pd.DataFrame) -> tuple[bool, list[str]]:
        """
        Validate DataFrame schema and data quality.

        Args:
            df: DataFrame to validate

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Check required columns
        missing_cols = set(self.required_columns) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {missing_cols}")
            return False, errors

        # Check for missing values
        null_counts = df[self.required_columns].isnull().sum()
        if null_counts.any():
            null_cols = null_counts[null_counts > 0].to_dict()
            errors.append(f"Columns with missing values: {null_cols}")

        # Check data types and ranges
        try:
            # Validate numeric columns
            numeric_cols = ["lines_changed", "test_coverage", "age_days", "num_comments"]
            for col in numeric_cols:
                if not pd.api.types.is_numeric_dtype(df[col]):
                    errors.append(f"Column {col} must be numeric")

            # Validate categorical columns
            categorical_validations = {
                "component": ["ui", "backend", "database", "api"],
                "priority": ["low", "medium", "high"],
                "reporter_experience": ["junior", "mid", "senior"],
                "issue_complexity": ["simple", "medium", "complex"],
                "has_stacktrace": [0, 1],
                "severity": ["low", "medium", "high"]
            }

            for col, valid_values in categorical_validations.items():
                invalid = set(df[col].unique()) - set(valid_values)
                if invalid:
                    errors.append(f"Invalid values in {col}: {invalid}")

        except Exception as e:
            errors.append(f"Validation error: {str(e)}")

        # Check data distribution
        if len(df) < 10:
            errors.append("Dataset too small: minimum 10 samples required")

        # Check class balance
        class_counts = df["severity"].value_counts()
        min_class_ratio = class_counts.min() / len(df)
        if min_class_ratio < 0.05:  # At least 5% per class
            errors.append(f"Severe class imbalance detected: {class_counts.to_dict()}")

        return len(errors) == 0, errors

    def validate_single_record(self, record: dict) -> tuple[bool, str]:
        """
        Validate a single prediction request.

        Args:
            record: Dictionary with feature values

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            BugFeatures(**record)
            return True, ""
        except Exception as e:
            return False, str(e)
