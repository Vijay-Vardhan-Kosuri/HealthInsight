"""Serializers for clinical records."""
from rest_framework import serializers

from .models import (
    Allergy,
    ClinicalObservation,
    LaboratoryResult,
    MedicalCondition,
    Medication,
    PatientCondition,
    PatientMedication,
    PatientVisit,
)


class MedicalConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalCondition
        fields = ["id", "icd10_code", "name", "category", "description"]


class PatientConditionSerializer(serializers.ModelSerializer):
    condition_name = serializers.CharField(source="condition.name", read_only=True)
    icd10_code = serializers.CharField(source="condition.icd10_code", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = PatientCondition
        fields = [
            "id",
            "patient",
            "patient_name",
            "condition",
            "condition_name",
            "icd10_code",
            "diagnosed_date",
            "severity",
            "status",
            "notes",
            "recorded_by",
            "created_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at"]


class AllergySerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = Allergy
        fields = [
            "id",
            "patient",
            "patient_name",
            "allergen",
            "reaction",
            "severity",
            "is_active",
            "recorded_by",
            "created_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at"]


class MedicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medication
        fields = ["id", "name", "generic_name", "drug_class", "dosage_form"]


class PatientMedicationSerializer(serializers.ModelSerializer):
    medication_name = serializers.CharField(source="medication.name", read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = PatientMedication
        fields = [
            "id",
            "patient",
            "patient_name",
            "medication",
            "medication_name",
            "dosage",
            "frequency",
            "start_date",
            "end_date",
            "is_active",
            "prescribed_by",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "prescribed_by", "created_at"]


class ClinicalObservationSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    recorded_by_name = serializers.CharField(
        source="recorded_by.full_name", read_only=True, default=""
    )

    class Meta:
        model = ClinicalObservation
        fields = [
            "id",
            "patient",
            "patient_name",
            "recorded_by",
            "recorded_by_name",
            "observation_type",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "temperature_c",
            "spo2_percent",
            "glucose_mg_dl",
            "cholesterol_mg_dl",
            "creatinine_mg_dl",
            "hba1c_percent",
            "notes",
            "observed_at",
            "created_at",
        ]
        read_only_fields = ["id", "recorded_by", "created_at"]


class PatientVisitSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True, default="")
    department_name = serializers.CharField(
        source="department.name", read_only=True, default=""
    )

    class Meta:
        model = PatientVisit
        fields = [
            "id",
            "patient",
            "patient_name",
            "doctor",
            "doctor_name",
            "department",
            "department_name",
            "visit_type",
            "visit_date",
            "chief_complaint",
            "diagnosis_summary",
            "follow_up_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class LaboratoryResultSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)

    class Meta:
        model = LaboratoryResult
        fields = [
            "id",
            "patient",
            "patient_name",
            "ordered_by",
            "test_name",
            "test_code",
            "value_numeric",
            "value_text",
            "unit",
            "reference_range",
            "is_abnormal",
            "collected_at",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "ordered_by", "created_at"]
