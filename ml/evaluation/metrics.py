"""Comprehensive ML classification, calibration, and subgroup fairness metrics."""
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_prob: np.ndarray,
    X_test: pd.DataFrame | None = None,
) -> dict[str, Any]:
    """Compute accuracy, precision, recall, F1, ROC-AUC, sensitivity, specificity, and subgroup metrics."""
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = (int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1]))
    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0

    try:
        auc = float(roc_auc_score(y_true, y_prob))
    except ValueError:
        auc = 0.5

    try:
        brier = float(brier_score_loss(y_true, y_prob))
    except ValueError:
        brier = 0.25

    subgroup_metrics: dict[str, dict[str, Any]] = {}
    if X_test is not None and "sex" in X_test.columns:
        for group_val in X_test["sex"].dropna().unique():
            mask = (X_test["sex"] == group_val).to_numpy()
            if mask.sum() >= 10:
                subgroup_metrics[f"sex={group_val}"] = {
                    "count": int(mask.sum()),
                    "accuracy": round(float(accuracy_score(y_true[mask], y_pred[mask])), 4),
                    "recall": round(float(recall_score(y_true[mask], y_pred[mask], zero_division=0)), 4),
                }

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(auc, 4),
        "sensitivity": round(float(sensitivity), 4),
        "specificity": round(float(specificity), 4),
        "brier_score": round(brier, 4),
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "subgroup_metrics": subgroup_metrics,
    }
