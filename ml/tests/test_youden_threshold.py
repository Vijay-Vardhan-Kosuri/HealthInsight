"""Unit tests for Youden J optimal threshold finder."""
import numpy as np

from ml.evaluation.calibration import find_youden_optimal_threshold


def test_youden_threshold_in_unit_interval():
    y_true = np.array([0, 0, 1, 1, 0, 1])
    y_prob = np.array([0.2, 0.3, 0.6, 0.9, 0.4, 0.8])
    res = find_youden_optimal_threshold(y_true, y_prob)
    assert 0.0 <= res["optimal_threshold"] <= 1.0
    assert res["youden_j"] > 0.5
