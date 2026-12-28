"""Tests for synthetic Cardiovascular dataset schema and bounds."""
from ml.datasets.synthetic_generator import generate_synthetic_dataset


def test_cardiovascular_synthetic_dataset_bounds():
    df = generate_synthetic_dataset("CARDIOVASCULAR", n_samples=250, seed=202)
    assert len(df) == 250
    assert df["cholesterol_mg_dl"].between(100, 450).all()
    assert set(df["smoking"].unique()).issubset({"YES", "NO"})
