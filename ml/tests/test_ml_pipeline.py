"""Unit and integration tests for the standalone ML package."""
from pathlib import Path

from ml.datasets.synthetic_generator import DISEASE_SCHEMAS, generate_synthetic_dataset
from ml.inference.predictor import CLINICAL_SAFETY_DISCLAIMER, predict_risk
from ml.preprocessing.pipeline import validate_feature_payload
from ml.training.trainer import train_disease_model


def test_all_four_diseases_train_and_predict(tmp_path: Path):
    for disease in DISEASE_SCHEMAS:
        df = generate_synthetic_dataset(disease, n_samples=200, seed=42)
        assert len(df) == 200
        res = train_disease_model(
            disease_type=disease,
            algorithm="logistic_regression",
            df=df,
            registry_dir=tmp_path,
            version_tag="v1-test",
        )
        assert Path(res["artifact_path"]).exists()
        assert res["metrics"]["roc_auc"] >= 0.5

        sample_row = df.drop(columns=["target"]).iloc[0].to_dict()
        ok, errs = validate_feature_payload(disease, sample_row)
        assert ok, f"Validation failed for {disease}: {errs}"

        pred = predict_risk(res["artifact_path"], sample_row)
        assert 0.0 <= pred["probability"] <= 1.0
        assert pred["risk_category"] in ("LOW", "MODERATE", "HIGH", "CRITICAL")
        assert pred["disclaimer"] == CLINICAL_SAFETY_DISCLAIMER
