"""Unit tests for MLModel unique (disease_type, algorithm) constraint."""
import pytest
from apps.ml_models.models import MLModel
from django.db import IntegrityError


@pytest.mark.django_db
def test_ml_model_unique_disease_algorithm():
    MLModel.objects.create(name="Diabetes RF", disease_type="DIABETES", algorithm="random_forest")
    with pytest.raises(IntegrityError):
        MLModel.objects.create(name="Duplicate", disease_type="DIABETES", algorithm="random_forest")
