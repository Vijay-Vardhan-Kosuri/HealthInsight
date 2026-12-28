"""Normalized clinical record models."""
from datetime import date

from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models
from django.utils import timezone


class MedicalCondition(UUIDTimeStampedModel):
    """Reference catalog of medical conditions."""

    icd10_code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=200, db_index=True)
    category = models.CharField(max_length=100, db_index=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = "medical_conditions"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.icd10_code} - {self.name}"


class PatientCondition(UUIDTimeStampedModel):
    """Recorded medical condition for a specific patient."""

    class Severity(models.TextChoices):
        MILD = "MILD", "Mild"
        MODERATE = "MODERATE", "Moderate"
        SEVERE = "SEVERE", "Severe"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        MANAGED = "MANAGED", "Managed"
        RESOLVED = "RESOLVED", "Resolved"

    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="conditions"
    )
    condition = models.ForeignKey(
        MedicalCondition, on_delete=models.PROTECT, related_name="patient_conditions"
    )
    diagnosed_date = models.DateField(null=True, blank=True)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MODERATE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_conditions",
    )

    class Meta:
        db_table = "patient_conditions"
        ordering = ["-created_at"]


class Allergy(UUIDTimeStampedModel):
    """Recorded patient allergy."""

    class Severity(models.TextChoices):
        MILD = "MILD", "Mild"
        MODERATE = "MODERATE", "Moderate"
        SEVERE = "SEVERE", "Severe"
        LIFE_THREATENING = "LIFE_THREATENING", "Life-Threatening"

    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="allergies"
    )
    allergen = models.CharField(max_length=150)
    reaction = models.CharField(max_length=255)
    severity = models.CharField(max_length=24, choices=Severity.choices, default=Severity.MODERATE)
    is_active = models.BooleanField(default=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_allergies",
    )

    class Meta:
        db_table = "allergies"
        ordering = ["-created_at"]


class Medication(UUIDTimeStampedModel):
    """Reference catalog of medications."""

    name = models.CharField(max_length=150, unique=True)
    generic_name = models.CharField(max_length=150, blank=True)
    drug_class = models.CharField(max_length=120, blank=True)
    dosage_form = models.CharField(max_length=80, default="Tablet")

    class Meta:
        db_table = "medications"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class PatientMedication(UUIDTimeStampedModel):
    """Medication history and active prescriptions for a patient."""

    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="medications"
    )
    medication = models.ForeignKey(
        Medication, on_delete=models.PROTECT, related_name="patient_medications"
    )
    dosage = models.CharField(max_length=100)
    frequency = models.CharField(max_length=100)
    start_date = models.DateField(default=date.today)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    prescribed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="prescribed_medications",
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "patient_medications"
        ordering = ["-start_date", "-created_at"]


class ClinicalObservation(UUIDTimeStampedModel):
    """Time-stamped clinical vitals and biomarker observations."""

    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="observations"
    )
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_observations",
    )
    observation_type = models.CharField(max_length=80, default="ROUTINE_CHECKUP")
    systolic_bp = models.PositiveIntegerField(null=True, blank=True)
    diastolic_bp = models.PositiveIntegerField(null=True, blank=True)
    heart_rate = models.PositiveIntegerField(null=True, blank=True)
    temperature_c = models.FloatField(null=True, blank=True)
    spo2_percent = models.FloatField(null=True, blank=True)
    glucose_mg_dl = models.FloatField(null=True, blank=True)
    cholesterol_mg_dl = models.FloatField(null=True, blank=True)
    creatinine_mg_dl = models.FloatField(null=True, blank=True)
    hba1c_percent = models.FloatField(null=True, blank=True)
    notes = models.TextField(blank=True)
    observed_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        db_table = "clinical_observations"
        ordering = ["-observed_at"]


class PatientVisit(UUIDTimeStampedModel):
    """Outpatient, inpatient, or teleconsultation visit record."""

    class VisitType(models.TextChoices):
        OUTPATIENT = "OUTPATIENT", "Outpatient"
        INPATIENT = "INPATIENT", "Inpatient"
        EMERGENCY = "EMERGENCY", "Emergency"
        TELEHEALTH = "TELEHEALTH", "Telehealth"

    class VisitStatus(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="visits"
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doctor_visits",
    )
    department = models.ForeignKey(
        "organizations.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="visits",
    )
    visit_type = models.CharField(
        max_length=20, choices=VisitType.choices, default=VisitType.OUTPATIENT
    )
    visit_date = models.DateTimeField(default=timezone.now, db_index=True)
    chief_complaint = models.CharField(max_length=255)
    diagnosis_summary = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=VisitStatus.choices, default=VisitStatus.COMPLETED
    )

    class Meta:
        db_table = "patient_visits"
        ordering = ["-visit_date"]


class LaboratoryResult(UUIDTimeStampedModel):
    """Laboratory diagnostic test result for a patient."""

    patient = models.ForeignKey(
        "patients.Patient", on_delete=models.CASCADE, related_name="lab_results"
    )
    ordered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ordered_lab_results",
    )
    test_name = models.CharField(max_length=150, db_index=True)
    test_code = models.CharField(max_length=50, blank=True)
    value_numeric = models.FloatField(null=True, blank=True)
    value_text = models.CharField(max_length=150, blank=True)
    unit = models.CharField(max_length=40, blank=True)
    reference_range = models.CharField(max_length=100, blank=True)
    is_abnormal = models.BooleanField(default=False, db_index=True)
    collected_at = models.DateTimeField(default=timezone.now, db_index=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "laboratory_results"
        ordering = ["-collected_at"]
