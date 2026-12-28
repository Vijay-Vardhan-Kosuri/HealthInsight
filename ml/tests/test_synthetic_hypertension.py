"""Tests for synthetic Hypertension dataset schema and bounds."""
from ml.datasets.synthetic_generator import generate_synthetic_dataset


def test_hypertension_synthetic_dataset_bounds():
    df = generate_synthetic_dataset("HYPERTENSION", n_samples=250, seed=303)
    assert len(df) == 250
    assert df["sodium_intake_score"].between(1, 10).all()
    assert 0.15 <= df["target"].mean() <= 0.65
