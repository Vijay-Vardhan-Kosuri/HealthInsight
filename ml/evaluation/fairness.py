"""Subgroup fairness and bias auditing for clinical ML models."""
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, recall_score


def audit_subgroup_fairness(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    sensitive_series: pd.Series,
    min_group_size: int = 10,
) -> dict[str, Any]:
    """Compute selection rate, TPR (recall), accuracy, and disparate impact across subgroups."""
    groups: dict[str, dict[str, Any]] = {}
    positive_rates: list[float] = []
    recalls: list[float] = []

    for val in sensitive_series.dropna().unique():
        mask = (sensitive_series == val).to_numpy()
        if int(mask.sum()) < min_group_size:
            continue
        pos_rate = float(np.mean(y_pred[mask]))
        rec = float(recall_score(y_true[mask], y_pred[mask], zero_division=0))
        acc = float(accuracy_score(y_true[mask], y_pred[mask]))
        groups[str(val)] = {
            "count": int(mask.sum()),
            "positive_prediction_rate": round(pos_rate, 4),
            "recall": round(rec, 4),
            "accuracy": round(acc, 4),
        }
        positive_rates.append(pos_rate)
        recalls.append(rec)

    disparate_impact = 1.0
    if len(positive_rates) >= 2 and max(positive_rates) > 0:
        disparate_impact = round(min(positive_rates) / max(positive_rates), 4)

    tpr_gap = round(max(recalls) - min(recalls), 4) if len(recalls) >= 2 else 0.0

    return {
        "subgroups": groups,
        "disparate_impact_ratio": disparate_impact,
        "equal_opportunity_gap": tpr_gap,
        "passes_four_fifths_rule": disparate_impact >= 0.8,
    }
