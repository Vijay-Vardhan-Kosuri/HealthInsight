"""Tests for synthetic CKD dataset schema and bounds."""
from ml.datasets.synthetic_generator import generate_synthetic_dataset


def test_ckd_synthetic_dataset_bounds():
    df = generate_synthetic_dataset("CKD", n_samples=250, seed=404)
    assert len(df) == 250
    assert df["creatinine_mg_dl"].between(0.3, 12.0).all()
    assert df["hemoglobin_g_dl"].between(5.0, 20.0).all()
