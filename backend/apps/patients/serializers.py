"""Serializers for Patient, PatientContact, and PatientDocument."""
from rest_framework import serializers

from .models import Patient, PatientContact, PatientDocument


class PatientContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientContact
        fields = [
            "id",
            "email",
            "phone",
            "emergency_contact_name",
            "emergency_contact_phone",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]


class PatientDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(
        source="uploaded_by.full_name", read_only=True, default=""
    )

    class Meta:
        model = PatientDocument
        fields = [
            "id",
            "patient",
            "uploaded_by",
            "uploaded_by_name",
            "title",
            "document_type",
            "file",
            "notes",
            "created_at",
        ]
        read_only_fields = ["id", "patient", "uploaded_by", "created_at"]


class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    blood_pressure = serializers.CharField(read_only=True)
    organization_name = serializers.CharField(
        source="organization.name", read_only=True, default=""
    )
    department_name = serializers.CharField(
        source="department.name", read_only=True, default=""
    )
    assigned_doctor_name = serializers.CharField(
        source="assigned_doctor.full_name", read_only=True, default=""
    )
    contact = PatientContactSerializer(required=False)

    class Meta:
        model = Patient
        fields = [
            "id",
            "patient_code",
            "user",
            "organization",
            "organization_name",
            "department",
            "department_name",
            "assigned_doctor",
            "assigned_doctor_name",
            "first_name",
            "last_name",
            "full_name",
            "date_of_birth",
            "age",
            "sex",
            "blood_group",
            "height_cm",
            "weight_kg",
            "bmi",
            "systolic_bp",
            "diastolic_bp",
            "blood_pressure",
            "heart_rate",
            "smoking_status",
            "alcohol_use",
            "status",
            "notes",
            "contact",
            "is_archived",
            "archived_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "patient_code",
            "bmi",
            "is_archived",
            "archived_at",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data: dict) -> Patient:
        contact_data = validated_data.pop("contact", None)
        patient = Patient.objects.create(**validated_data)
        if contact_data:
            PatientContact.objects.create(patient=patient, **contact_data)
        else:
            PatientContact.objects.create(patient=patient)
        return patient

    def update(self, instance: Patient, validated_data: dict) -> Patient:
        contact_data = validated_data.pop("contact", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if contact_data:
            contact, _ = PatientContact.objects.get_or_create(patient=instance)
            for attr, val in contact_data.items():
                setattr(contact, attr, val)
            contact.save()
        return instance
