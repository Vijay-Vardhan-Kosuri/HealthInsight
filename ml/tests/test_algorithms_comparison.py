"""Tests for training multiple candidate algorithms on a scoped disease."""
from ml.datasets.synthetic_generator import generate_synthetic_dataset
from ml.training.trainer import train_disease_model


def test_multiple_algorithms_train_cleanly():
    df = generate_synthetic_dataset("DIABETES", n_samples=250, seed=42)
    for algo in ("logistic_regression", "decision_tree", "gradient_boosting"):
        res = train_disease_model("DIABETES", algorithm=algo, df=df)
        assert res["metrics"]["accuracy"] > 0.5
        assert res["metrics"]["roc_auc"] > 0.5
