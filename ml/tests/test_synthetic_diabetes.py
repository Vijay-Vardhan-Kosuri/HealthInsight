"""Tests for synthetic Diabetes dataset schema and statistical properties."""
from ml.datasets.synthetic_generator import generate_synthetic_dataset


def test_diabetes_synthetic_dataset_schema_and_balance():
    df = generate_synthetic_dataset("DIABETES", n_samples=300, seed=101)
    assert len(df) == 300
    assert {"age", "bmi", "glucose_mg_dl", "hba1c_percent", "target"}.issubset(df.columns)
    pos_rate = df["target"].mean()
    assert 0.15 <= pos_rate <= 0.65
