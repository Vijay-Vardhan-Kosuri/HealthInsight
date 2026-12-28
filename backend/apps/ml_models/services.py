"""Services for training, registering, and activating ML models."""
import pandas as pd
from django.conf import settings
from django.utils import timezone

from apps.datasets.models import UploadedDataset
from ml.training.trainer import train_disease_model

from .models import MLModel, ModelMetric, ModelVersion


def train_and_register_model(
    *,
    disease_type: str,
    algorithm: str = "random_forest",
    dataset_id: str | None = None,
    trained_by=None,
    set_production: bool = True,
) -> ModelVersion:
    """Train a clinically scoped ML model and persist version + metrics in the registry."""
    disease = disease_type.upper()
    df = None
    dataset_obj = None
    if dataset_id:
        dataset_obj = UploadedDataset.objects.filter(id=dataset_id, is_validated=True).first()
        if dataset_obj:
            df = pd.read_csv(dataset_obj.file.path)

    ml_model, _ = MLModel.objects.get_or_create(
        disease_type=disease,
        algorithm=algorithm,
        defaults={
            "name": f"{disease.title()} Risk ({algorithm.replace('_', ' ').title()})",
            "description": f"Clinically scoped {disease} screening classifier using {algorithm}.",
        },
    )

    existing_count = ModelVersion.objects.filter(ml_model=ml_model).count()
    version_tag = f"v1.{existing_count}.{timezone.now().strftime('%Y%m%d%H%M%S')}"

    result = train_disease_model(
        disease_type=disease,
        algorithm=algorithm,
        df=df,
        registry_dir=settings.ML_MODEL_REGISTRY_DIR,
        version_tag=version_tag,
        test_size=settings.ML_DEFAULT_TEST_SIZE,
        seed=settings.ML_RANDOM_SEED,
    )

    if set_production:
        ModelVersion.objects.filter(ml_model__disease_type=disease, is_production=True).update(
            is_production=False
        )

    mv = ModelVersion.objects.create(
        ml_model=ml_model,
        version=version_tag,
        artifact_path=result["artifact_path"],
        training_dataset=dataset_obj,
        train_samples=result["train_samples"],
        test_samples=result["test_samples"],
        is_production=set_production,
        trained_by=trained_by,
    )

    m = result["metrics"]
    ModelMetric.objects.create(
        model_version=mv,
        accuracy=m["accuracy"],
        precision=m["precision"],
        recall=m["recall"],
        f1_score=m["f1_score"],
        roc_auc=m["roc_auc"],
        sensitivity=m["sensitivity"],
        specificity=m["specificity"],
        brier_score=m["brier_score"],
        cv_roc_auc_mean=m["cv_roc_auc_mean"],
        cv_roc_auc_std=m["cv_roc_auc_std"],
        confusion_matrix=m["confusion_matrix"],
        subgroup_metrics=m["subgroup_metrics"],
    )
    return mv
