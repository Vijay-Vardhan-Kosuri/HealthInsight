"""Unit tests for ML risk categorization thresholds."""
from ml.inference.predictor import categorize_risk


def test_categorize_risk_thresholds():
    assert categorize_risk(0.10) == "LOW"
    assert categorize_risk(0.30) == "MODERATE"
    assert categorize_risk(0.60) == "HIGH"
    assert categorize_risk(0.85) == "CRITICAL"
