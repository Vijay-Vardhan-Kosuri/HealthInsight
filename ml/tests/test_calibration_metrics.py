"""Tests for model probability calibration and Youden threshold selection."""
import numpy as np

from ml.evaluation.calibration import compute_calibration_curve, find_youden_optimal_threshold


def test_calibration_curve_and_youden_threshold():
    y_true = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    y_prob = np.array([0.1, 0.2, 0.25, 0.3, 0.7, 0.8, 0.85, 0.95])
    cal = compute_calibration_curve(y_true, y_prob, n_bins=5)
    assert 0.0 <= cal["expected_calibration_error"] <= 1.0
    assert len(cal["bins"]) > 0

    opt = find_youden_optimal_threshold(y_true, y_prob)
    assert opt["sensitivity"] == 1.0
    assert opt["specificity"] == 1.0
