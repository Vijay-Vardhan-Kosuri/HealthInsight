"""Probability calibration, reliability curve, and optimal threshold evaluation."""
from typing import Any

import numpy as np
from sklearn.metrics import roc_curve


def compute_calibration_curve(
    y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 10
) -> dict[str, Any]:
    """Compute reliability bins and Expected Calibration Error (ECE)."""
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    bin_details = []
    ece = 0.0
    total = max(len(y_true), 1)

    for i in range(n_bins):
        low, high = bins[i], bins[i + 1]
        if i == n_bins - 1:
            mask = (y_prob >= low) & (y_prob <= high)
        else:
            mask = (y_prob >= low) & (y_prob < high)
        count = int(mask.sum())
        if count > 0:
            mean_pred = float(np.mean(y_prob[mask]))
            frac_pos = float(np.mean(y_true[mask]))
            ece += (count / total) * abs(frac_pos - mean_pred)
            bin_details.append(
                {
                    "bin": f"{low:.1f}-{high:.1f}",
                    "count": count,
                    "mean_predicted_prob": round(mean_pred, 4),
                    "observed_positive_rate": round(frac_pos, 4),
                }
            )
    return {
        "expected_calibration_error": round(float(ece), 4),
        "bins": bin_details,
    }


def find_youden_optimal_threshold(y_true: np.ndarray, y_prob: np.ndarray) -> dict[str, float]:
    """Identify the probability threshold maximizing Youden's J statistic (sensitivity + specificity - 1)."""
    fpr, tpr, thresholds = roc_curve(y_true, y_prob)
    j_scores = tpr - fpr
    best_idx = int(np.argmax(j_scores))
    return {
        "optimal_threshold": round(float(thresholds[best_idx]), 4),
        "sensitivity": round(float(tpr[best_idx]), 4),
        "specificity": round(float(1.0 - fpr[best_idx]), 4),
        "youden_j": round(float(j_scores[best_idx]), 4),
    }
