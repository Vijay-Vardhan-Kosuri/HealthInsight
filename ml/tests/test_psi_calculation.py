"""Unit tests for Population Stability Index (PSI) calculation."""
import numpy as np

from ml.monitoring.drift import calculate_psi


def test_psi_is_near_zero_for_identical_distributions():
    rng = np.random.default_rng(10)
    dist = rng.normal(100, 15, 500)
    assert calculate_psi(dist, dist) < 0.01
