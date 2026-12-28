"""Unit tests for Scikit-learn ColumnTransformer preprocessor."""
import pandas as pd

from ml.preprocessing.pipeline import build_preprocessor


def test_preprocessor_handles_missing_numeric_and_categorical():
    pre = build_preprocessor(["age", "bmi"], ["sex"])
    df = pd.DataFrame([{"age": 45, "bmi": None, "sex": "MALE"}, {"age": 50, "bmi": 28.0, "sex": "FEMALE"}])
    transformed = pre.fit_transform(df)
    assert transformed.shape[0] == 2
    assert transformed.shape[1] >= 3
