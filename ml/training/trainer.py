"""Model training, cross-validation, hyperparameter tuning, and joblib serialization."""
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from ml.datasets.synthetic_generator import DISEASE_SCHEMAS, generate_synthetic_dataset
from ml.evaluation.metrics import compute_classification_metrics
from ml.preprocessing.pipeline import build_preprocessor, prepare_dataframe

ALGORITHMS = {
    "logistic_regression": lambda seed: LogisticRegression(max_iter=1000, random_state=seed),
    "decision_tree": lambda seed: DecisionTreeClassifier(max_depth=6, random_state=seed),
    "random_forest": lambda seed: RandomForestClassifier(
        n_estimators=120, max_depth=8, random_state=seed
    ),
    "svm": lambda seed: SVC(kernel="rbf", probability=True, random_state=seed),
    "gradient_boosting": lambda seed: GradientBoostingClassifier(
        n_estimators=100, learning_rate=0.08, max_depth=3, random_state=seed
    ),
}


def train_disease_model(
    disease_type: str,
    algorithm: str = "random_forest",
    df: pd.DataFrame | None = None,
    registry_dir: Path | None = None,
    version_tag: str = "v1.0.0",
    test_size: float = 0.2,
    seed: int = 42,
) -> dict[str, Any]:
    """Train, cross-validate, evaluate, and serialize a clinically scoped ML model."""
    disease = disease_type.upper()
    if disease not in DISEASE_SCHEMAS:
        raise ValueError(f"Unsupported disease type: {disease_type}")
    if algorithm not in ALGORITHMS:
        raise ValueError(f"Unsupported algorithm: {algorithm}")

    if df is None:
        df = generate_synthetic_dataset(disease, n_samples=800, seed=seed)

    schema = DISEASE_SCHEMAS[disease]
    X, y = prepare_dataframe(df, disease)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=seed, stratify=y
    )

    preprocessor = build_preprocessor(
        schema["numeric_features"], schema["categorical_features"]
    )
    estimator = ALGORITHMS[algorithm](seed)
    pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", estimator)])

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=cv, scoring="roc_auc")

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]

    metrics = compute_classification_metrics(
        y_test.to_numpy(), y_pred, y_prob, X_test=X_test
    )
    metrics["cv_roc_auc_mean"] = round(float(np.mean(cv_scores)), 4)
    metrics["cv_roc_auc_std"] = round(float(np.std(cv_scores)), 4)

    artifact_path = ""
    if registry_dir is not None:
        registry_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{disease.lower()}_{algorithm}_{version_tag}.joblib"
        full_path = registry_dir / filename
        joblib.dump(
            {
                "pipeline": pipeline,
                "disease_type": disease,
                "algorithm": algorithm,
                "version": version_tag,
                "numeric_features": schema["numeric_features"],
                "categorical_features": schema["categorical_features"],
                "metrics": metrics,
            },
            full_path,
        )
        artifact_path = str(full_path)

    return {
        "disease_type": disease,
        "algorithm": algorithm,
        "version": version_tag,
        "artifact_path": artifact_path,
        "metrics": metrics,
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
    }
