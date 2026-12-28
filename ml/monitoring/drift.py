"""Feature distribution drift monitoring using Population Stability Index (PSI) and KS test."""
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp


def calculate_psi(expected: np.ndarray, actual: np.ndarray, buckets: int = 10) -> float:
    """Compute Population Stability Index between baseline and current numeric distributions."""
    eps = 1e-6
    quantiles = np.linspace(0, 100, buckets + 1)
    bin_edges = np.unique(np.percentile(expected, quantiles))
    if len(bin_edges) < 3:
        return 0.0

    exp_counts, _ = np.histogram(expected, bins=bin_edges)
    act_counts, _ = np.histogram(actual, bins=bin_edges)

    exp_pct = np.clip(exp_counts / max(len(expected), 1), eps, 1.0)
    act_pct = np.clip(act_counts / max(len(actual), 1), eps, 1.0)
    psi = np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct))
    return round(float(psi), 4)


def detect_dataset_drift(
    baseline_df: pd.DataFrame, current_df: pd.DataFrame, numeric_columns: list[str]
) -> dict[str, Any]:
    """Evaluate PSI and two-sample KS test for each shared numeric clinical feature."""
    feature_reports: dict[str, dict[str, Any]] = {}
    drifted_features: list[str] = []

    for col in numeric_columns:
        if col not in baseline_df.columns or col not in current_df.columns:
            continue
        base_vals = baseline_df[col].dropna().to_numpy(dtype=float)
        curr_vals = current_df[col].dropna().to_numpy(dtype=float)
        if len(base_vals) < 10 or len(curr_vals) < 10:
            continue

        psi = calculate_psi(base_vals, curr_vals)
        ks_stat, ks_p = ks_2samp(base_vals, curr_vals)
        status = "STABLE" if psi < 0.1 else ("MODERATE_DRIFT" if psi < 0.25 else "SIGNIFICANT_DRIFT")
        if psi >= 0.25:
            drifted_features.append(col)

        feature_reports[col] = {
            "psi": psi,
            "ks_statistic": round(float(ks_stat), 4),
            "ks_p_value": round(float(ks_p), 4),
            "status": status,
        }

    return {
        "drifted_features": drifted_features,
        "has_significant_drift": len(drifted_features) > 0,
        "features": feature_reports,
    }
