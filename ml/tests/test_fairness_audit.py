"""Tests for subgroup fairness and disparate impact auditing."""
import numpy as np
import pandas as pd

from ml.evaluation.fairness import audit_subgroup_fairness


def test_subgroup_fairness_passes_when_rates_are_balanced():
    y_true = np.array([1, 0] * 20)
    y_pred = np.array([1, 0] * 20)
    sex = pd.Series(["MALE", "MALE", "FEMALE", "FEMALE"] * 10)
    report = audit_subgroup_fairness(y_true, y_pred, sex, min_group_size=10)
    assert report["disparate_impact_ratio"] == 1.0
    assert report["passes_four_fifths_rule"] is True
