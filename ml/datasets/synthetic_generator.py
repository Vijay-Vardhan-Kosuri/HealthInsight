"""Synthetic clinical dataset generators for the 4 scoped prediction use cases."""
from pathlib import Path

import numpy as np
import pandas as pd

DISEASE_SCHEMAS: dict[str, dict] = {
    "DIABETES": {
        "target": "target",
        "numeric_features": [
            "age",
            "bmi",
            "glucose_mg_dl",
            "hba1c_percent",
            "systolic_bp",
            "diastolic_bp",
            "physical_activity_score",
        ],
        "categorical_features": ["sex", "family_history"],
        "bounds": {
            "age": (18, 100),
            "bmi": (12.0, 65.0),
            "glucose_mg_dl": (50.0, 500.0),
            "hba1c_percent": (3.5, 16.0),
            "systolic_bp": (70, 250),
            "diastolic_bp": (40, 150),
            "physical_activity_score": (0, 10),
        },
    },
    "CARDIOVASCULAR": {
        "target": "target",
        "numeric_features": [
            "age",
            "bmi",
            "systolic_bp",
            "diastolic_bp",
            "cholesterol_mg_dl",
            "heart_rate",
            "glucose_mg_dl",
        ],
        "categorical_features": ["sex", "smoking"],
        "bounds": {
            "age": (18, 100),
            "bmi": (12.0, 65.0),
            "systolic_bp": (70, 250),
            "diastolic_bp": (40, 150),
            "cholesterol_mg_dl": (100.0, 450.0),
            "heart_rate": (35, 200),
            "glucose_mg_dl": (50.0, 500.0),
        },
    },
    "HYPERTENSION": {
        "target": "target",
        "numeric_features": [
            "age",
            "bmi",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "sodium_intake_score",
        ],
        "categorical_features": ["sex", "smoking", "alcohol_use"],
        "bounds": {
            "age": (18, 100),
            "bmi": (12.0, 65.0),
            "systolic_bp": (70, 250),
            "diastolic_bp": (40, 150),
            "heart_rate": (35, 200),
            "sodium_intake_score": (1, 10),
        },
    },
    "CKD": {
        "target": "target",
        "numeric_features": [
            "age",
            "bmi",
            "systolic_bp",
            "creatinine_mg_dl",
            "glucose_mg_dl",
            "hemoglobin_g_dl",
        ],
        "categorical_features": ["sex", "diabetes_history", "hypertension_history"],
        "bounds": {
            "age": (18, 100),
            "bmi": (12.0, 65.0),
            "systolic_bp": (70, 250),
            "creatinine_mg_dl": (0.3, 12.0),
            "glucose_mg_dl": (50.0, 500.0),
            "hemoglobin_g_dl": (5.0, 20.0),
        },
    },
}


def generate_synthetic_dataset(
    disease_type: str, n_samples: int = 800, seed: int = 42
) -> pd.DataFrame:
    """Generate a reproducible, clinically plausible synthetic dataset for a specific disease."""
    rng = np.random.default_rng(seed)
    disease = disease_type.upper()

    age = rng.integers(20, 86, size=n_samples)
    bmi = np.clip(rng.normal(27.0, 5.2, size=n_samples), 16.0, 48.0).round(1)
    sex = rng.choice(["MALE", "FEMALE"], size=n_samples)
    sbp = np.clip(rng.normal(126, 18, size=n_samples) + (age - 45) * 0.35, 85, 210).astype(int)
    dbp = np.clip(rng.normal(80, 11, size=n_samples) + (age - 45) * 0.15, 55, 130).astype(int)
    hr = np.clip(rng.normal(76, 12, size=n_samples), 48, 135).astype(int)
    glucose = np.clip(rng.normal(108, 32, size=n_samples) + (bmi - 25) * 1.8, 65, 320).round(1)

    if disease == "DIABETES":
        hba1c = np.clip(4.8 + (glucose - 85) * 0.025 + rng.normal(0, 0.4, n_samples), 4.2, 13.0).round(2)
        family_history = rng.choice(["YES", "NO"], size=n_samples, p=[0.3, 0.7])
        activity = rng.integers(1, 10, size=n_samples)
        logit = (
            -6.2
            + 0.03 * age
            + 0.09 * bmi
            + 0.025 * glucose
            + 0.85 * hba1c
            - 0.15 * activity
            + np.where(family_history == "YES", 0.9, 0.0)
        )
        logit = logit - np.percentile(logit, 65)
        prob = 1.0 / (1.0 + np.exp(-logit))
        target = (rng.random(n_samples) < prob).astype(int)
        return pd.DataFrame(
            {
                "age": age,
                "bmi": bmi,
                "glucose_mg_dl": glucose,
                "hba1c_percent": hba1c,
                "systolic_bp": sbp,
                "diastolic_bp": dbp,
                "physical_activity_score": activity,
                "sex": sex,
                "family_history": family_history,
                "target": target,
            }
        )

    if disease == "CARDIOVASCULAR":
        cholesterol = np.clip(rng.normal(205, 42, size=n_samples) + (age - 45) * 0.5, 120, 380).round(1)
        smoking = rng.choice(["YES", "NO"], size=n_samples, p=[0.25, 0.75])
        logit = (
            -7.5
            + 0.045 * age
            + 0.05 * bmi
            + 0.028 * sbp
            + 0.012 * cholesterol
            + np.where(smoking == "YES", 1.1, 0.0)
        )
        logit = logit - np.percentile(logit, 65)
        prob = 1.0 / (1.0 + np.exp(-logit))
        target = (rng.random(n_samples) < prob).astype(int)
        return pd.DataFrame(
            {
                "age": age,
                "bmi": bmi,
                "systolic_bp": sbp,
                "diastolic_bp": dbp,
                "cholesterol_mg_dl": cholesterol,
                "heart_rate": hr,
                "glucose_mg_dl": glucose,
                "sex": sex,
                "smoking": smoking,
                "target": target,
            }
        )

    if disease == "HYPERTENSION":
        sodium = rng.integers(1, 11, size=n_samples)
        smoking = rng.choice(["YES", "NO"], size=n_samples, p=[0.22, 0.78])
        alcohol = rng.choice(["NONE", "MODERATE", "HEAVY"], size=n_samples, p=[0.5, 0.35, 0.15])
        logit = (
            -5.8
            + 0.035 * age
            + 0.06 * bmi
            + 0.032 * sbp
            + 0.02 * dbp
            + 0.22 * sodium
            + np.where(smoking == "YES", 0.6, 0.0)
            + np.where(alcohol == "HEAVY", 0.7, 0.0)
        )
        # Center logit around realistic ~32% prevalence
        logit = logit - np.percentile(logit, 68)
        prob = 1.0 / (1.0 + np.exp(-logit))
        target = (rng.random(n_samples) < prob).astype(int)
        return pd.DataFrame(
            {
                "age": age,
                "bmi": bmi,
                "systolic_bp": sbp,
                "diastolic_bp": dbp,
                "heart_rate": hr,
                "sodium_intake_score": sodium,
                "sex": sex,
                "smoking": smoking,
                "alcohol_use": alcohol,
                "target": target,
            }
        )

    if disease == "CKD":
        creatinine = np.clip(rng.lognormal(mean=0.05, sigma=0.45, size=n_samples), 0.4, 6.5).round(2)
        hemoglobin = np.clip(rng.normal(13.2, 1.8, size=n_samples) - (creatinine - 1.0) * 0.8, 7.0, 17.5).round(1)
        diabetes_hist = rng.choice(["YES", "NO"], size=n_samples, p=[0.28, 0.72])
        htn_hist = rng.choice(["YES", "NO"], size=n_samples, p=[0.35, 0.65])
        logit = (
            -4.8
            + 0.03 * age
            + 1.9 * creatinine
            - 0.25 * hemoglobin
            + 0.015 * sbp
            + np.where(diabetes_hist == "YES", 0.8, 0.0)
            + np.where(htn_hist == "YES", 0.7, 0.0)
        )
        logit = logit - np.percentile(logit, 65)
        prob = 1.0 / (1.0 + np.exp(-logit))
        target = (rng.random(n_samples) < prob).astype(int)
        return pd.DataFrame(
            {
                "age": age,
                "bmi": bmi,
                "systolic_bp": sbp,
                "creatinine_mg_dl": creatinine,
                "glucose_mg_dl": glucose,
                "hemoglobin_g_dl": hemoglobin,
                "sex": sex,
                "diabetes_history": diabetes_hist,
                "hypertension_history": htn_hist,
                "target": target,
            }
        )

    raise ValueError(f"Unsupported disease type: {disease_type}")


def save_all_synthetic_datasets(output_dir: Path, n_samples: int = 800, seed: int = 42) -> list[Path]:
    """Generate and save CSV files for all 4 scoped diseases."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for disease in DISEASE_SCHEMAS:
        df = generate_synthetic_dataset(disease, n_samples=n_samples, seed=seed)
        path = output_dir / f"{disease.lower()}_synthetic.csv"
        df.to_csv(path, index=False)
        paths.append(path)
    return paths
