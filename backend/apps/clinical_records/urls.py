"""URL routing for /api/medical-history/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AllergyViewSet,
    LaboratoryResultViewSet,
    MedicalConditionViewSet,
    MedicationCatalogViewSet,
    PatientConditionViewSet,
    PatientMedicationViewSet,
    PatientVisitViewSet,
)

router = DefaultRouter()
router.register(r"conditions-catalog", MedicalConditionViewSet, basename="condition-catalog")
router.register(r"medications-catalog", MedicationCatalogViewSet, basename="medication-catalog")
router.register(r"conditions", PatientConditionViewSet, basename="patient-condition")
router.register(r"allergies", AllergyViewSet, basename="allergy")
router.register(r"medications", PatientMedicationViewSet, basename="patient-medication")
router.register(r"visits", PatientVisitViewSet, basename="patient-visit")
router.register(r"labs", LaboratoryResultViewSet, basename="lab-result")

urlpatterns = [
    path("", include(router.urls)),
]
