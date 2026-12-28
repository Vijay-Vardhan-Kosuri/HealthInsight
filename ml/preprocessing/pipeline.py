"""Preprocessing, validation, and Scikit-learn ColumnTransformer builder."""
from typing import Any

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from ml.datasets.synthetic_generator import DISEASE_SCHEMAS


def validate_feature_payload(disease_type: str, payload: dict[str, Any]) -> tuple[bool, list[str]]:
    """Validate incoming prediction features against schema and physiological bounds."""
    disease = disease_type.upper()
    if disease not in DISEASE_SCHEMAS:
        return False, [f"Unsupported disease type: {disease_type}"]

    schema = DISEASE_SCHEMAS[disease]
    errors: list[str] = []

    for col in schema["numeric_features"]:
        if col not in payload or payload[col] is None or payload[col] == "":
            errors.append(f"Missing required numeric feature: {col}")
            continue
        try:
            val = float(payload[col])
        except (TypeError, ValueError):
            errors.append(f"Feature '{col}' must be numeric.")
            continue
        low, high = schema["bounds"].get(col, (-1e9, 1e9))
        if val < low or val > high:
            errors.append(f"Feature '{col}' value {val} is outside valid bounds [{low}, {high}].")

    for col in schema["categorical_features"]:
        if col not in payload or payload[col] in (None, ""):
            errors.append(f"Missing required categorical feature: {col}")

    return len(errors) == 0, errors


def build_preprocessor(numeric_features: list[str], categorical_features: list[str]) -> ColumnTransformer:
    """Build a Scikit-learn ColumnTransformer with median/mode imputation, scaling, and encoding."""
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_features),
            ("cat", categorical_pipeline, categorical_features),
        ],
        remainder="drop",
    )


def prepare_dataframe(df: pd.DataFrame, disease_type: str) -> tuple[pd.DataFrame, pd.Series]:
    """Validate and split a training dataframe into X (features) and y (binary target)."""
    schema = DISEASE_SCHEMAS[disease_type.upper()]
    required = schema["numeric_features"] + schema["categorical_features"] + [schema["target"]]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Training dataset missing required columns: {missing}")

    clean_df = df[required].dropna(subset=[schema["target"]]).copy()
    X = clean_df[schema["numeric_features"] + schema["categorical_features"]]
    y = clean_df[schema["target"]].astype(int)
    return X, y
