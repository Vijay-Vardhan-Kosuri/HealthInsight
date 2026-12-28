"""Tests for clinical feature engineering utilities."""
import pandas as pd

from ml.preprocessing.feature_engineering import (
    categorize_bmi_who,
    compute_metabolic_syndrome_flags,
    engineer_clinical_features,
)


def test_engineer_clinical_features_computes_map_and_pulse_pressure():
    df = pd.DataFrame([{"age": 50, "bmi": 28.0, "systolic_bp": 140, "diastolic_bp": 80}])
    enriched = engineer_clinical_features(df)
    assert enriched.loc[0, "pulse_pressure"] == 60.0
    assert enriched.loc[0, "mean_arterial_pressure"] == 100.0
    assert enriched.loc[0, "bmi_category"] == "OVERWEIGHT"


def test_bmi_who_and_metabolic_flags():
    assert categorize_bmi_who(17.5) == "UNDERWEIGHT"
    assert categorize_bmi_who(32.0) == "OBESE_CLASS_I"
    assert compute_metabolic_syndrome_flags({"bmi": 31, "systolic_bp": 135, "glucose_mg_dl": 112}) == 3
