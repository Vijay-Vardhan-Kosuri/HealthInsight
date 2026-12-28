"""Tests for PSI and KS feature drift detection."""
import numpy as np
import pandas as pd

from ml.monitoring.drift import detect_dataset_drift


def test_detect_dataset_drift_identifies_shifted_distribution():
    rng = np.random.default_rng(7)
    base = pd.DataFrame({"glucose": rng.normal(100, 10, 200), "age": rng.normal(45, 8, 200)})
    shifted = pd.DataFrame({"glucose": rng.normal(160, 15, 200), "age": rng.normal(45, 8, 200)})
    report = detect_dataset_drift(base, shifted, ["glucose", "age"])
    assert report["has_significant_drift"] is True
    assert "glucose" in report["drifted_features"]
