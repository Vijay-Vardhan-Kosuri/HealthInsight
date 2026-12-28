"""Domain-derived clinical feature engineering utilities for ML pipelines."""
from typing import Any

import numpy as np
import pandas as pd


def compute_pulse_pressure_series(df: pd.DataFrame) -> pd.Series:
    """Compute Pulse Pressure (SBP - DBP) if both columns exist."""
    if "systolic_bp" in df.columns and "diastolic_bp" in df.columns:
        return df["systolic_bp"].astype(float) - df["diastolic_bp"].astype(float)
    return pd.Series(np.zeros(len(df)), index=df.index)


def compute_map_series(df: pd.DataFrame) -> pd.Series:
    """Compute Mean Arterial Pressure: (SBP + 2*DBP) / 3."""
    if "systolic_bp" in df.columns and "diastolic_bp" in df.columns:
        return (df["systolic_bp"].astype(float) + 2.0 * df["diastolic_bp"].astype(float)) / 3.0
    return pd.Series(np.zeros(len(df)), index=df.index)


def categorize_bmi_who(bmi: float) -> str:
    """Map numeric BMI into WHO clinical weight categories."""
    if bmi < 18.5:
        return "UNDERWEIGHT"
    if bmi < 25.0:
        return "NORMAL"
    if bmi < 30.0:
        return "OVERWEIGHT"
    if bmi < 35.0:
        return "OBESE_CLASS_I"
    if bmi < 40.0:
        return "OBESE_CLASS_II"
    return "OBESE_CLASS_III"


def engineer_clinical_features(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of the dataframe enriched with derived hemodynamic & metabolic features."""
    out = df.copy()
    if "systolic_bp" in out.columns and "diastolic_bp" in out.columns:
        out["pulse_pressure"] = compute_pulse_pressure_series(out)
        out["mean_arterial_pressure"] = compute_map_series(out).round(2)
    if "bmi" in out.columns:
        out["bmi_category"] = out["bmi"].fillna(25.0).apply(lambda v: categorize_bmi_who(float(v)))
    if "age" in out.columns and "bmi" in out.columns:
        out["age_bmi_interaction"] = (out["age"].astype(float) * out["bmi"].astype(float) / 100.0).round(2)
    return out


def compute_metabolic_syndrome_flags(row: dict[str, Any]) -> int:
    """Count ATP-III style metabolic risk flags from available clinical indicators."""
    flags = 0
    if float(row.get("bmi", 0) or 0) >= 30.0:
        flags += 1
    if float(row.get("systolic_bp", 0) or 0) >= 130 or float(row.get("diastolic_bp", 0) or 0) >= 85:
        flags += 1
    if float(row.get("glucose_mg_dl", 0) or 0) >= 100.0:
        flags += 1
    return flags
