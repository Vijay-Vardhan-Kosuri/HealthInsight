"""Normalized Patient, PatientContact, and PatientDocument models."""
from datetime import date

from common.models import ArchivableModel, UUIDTimeStampedModel
from common.utils import calculate_bmi
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Patient(ArchivableModel):
    """Core patient demographic and baseline clinical indicator record."""

    class Sex(models.TextChoices):
        MALE = "MALE", "Male"
        FEMALE = "FEMALE", "Female"
        OTHER = "OTHER", "Other"

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"
        UNKNOWN = "UNKNOWN", "Unknown"

    class PatientStatus(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        CRITICAL = "CRITICAL", "Critical"
        DISCHARGED = "DISCHARGED", "Discharged"

    patient_code = models.CharField(max_length=40, unique=True, db_index=True, blank=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="patient_profile",
    )
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="patients",
    )
    department = models.ForeignKey(
        "organizations.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="patients",
    )
    assigned_doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_patients",
    )

    first_name = models.CharField(max_length=100, db_index=True)
    last_name = models.CharField(max_length=100, db_index=True)
    date_of_birth = models.DateField()
    sex = models.CharField(max_length=16, choices=Sex.choices, db_index=True)
    blood_group = models.CharField(
        max_length=10, choices=BloodGroup.choices, default=BloodGroup.UNKNOWN
    )

    height_cm = models.FloatField(
        null=True, blank=True, validators=[MinValueValidator(30.0), MaxValueValidator(260.0)]
    )
    weight_kg = models.FloatField(
        null=True, blank=True, validators=[MinValueValidator(1.0), MaxValueValidator(400.0)]
    )
    bmi = models.FloatField(null=True, blank=True)
    systolic_bp = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(50), MaxValueValidator(300)]
    )
    diastolic_bp = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(30), MaxValueValidator(200)]
    )
    heart_rate = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(25), MaxValueValidator(250)]
    )
    smoking_status = models.CharField(max_length=40, default="NEVER", blank=True)
    alcohol_use = models.CharField(max_length=40, default="NONE", blank=True)
    status = models.CharField(
        max_length=20, choices=PatientStatus.choices, default=PatientStatus.ACTIVE, db_index=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "patients"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "status", "is_archived"]),
            models.Index(fields=["last_name", "first_name"]),
        ]

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def age(self) -> int:
        today = date.today()
        return (
            today.year
            - self.date_of_birth.year
            - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        )

    @property
    def blood_pressure(self) -> str:
        if self.systolic_bp and self.diastolic_bp:
            return f"{self.systolic_bp}/{self.diastolic_bp}"
        return ""

    def save(self, *args, **kwargs):
        if not self.patient_code:
            year = date.today().year
            prefix = f"PAT-{year}-"
            last = (
                Patient.objects.filter(patient_code__startswith=prefix)
                .order_by("-patient_code")
                .first()
            )
            seq = 1
            if last:
                try:
                    seq = int(last.patient_code.split("-")[-1]) + 1
                except (ValueError, IndexError):
                    seq = Patient.objects.count() + 1
            self.patient_code = f"{prefix}{seq:05d}"

        computed_bmi = calculate_bmi(self.height_cm, self.weight_kg)
        if computed_bmi is not None:
            self.bmi = computed_bmi

        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.patient_code} - {self.full_name}"


class PatientContact(UUIDTimeStampedModel):
    """Contact and emergency contact details for a patient."""

    patient = models.OneToOneField(
        Patient,
        on_delete=models.CASCADE,
        related_name="contact",
    )
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    emergency_contact_name = models.CharField(max_length=150, blank=True)
    emergency_contact_phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default="India")

    class Meta:
        db_table = "patient_contacts"

    def __str__(self) -> str:
        return f"Contact for {self.patient.patient_code}"


class PatientDocument(UUIDTimeStampedModel):
    """Authorized clinical document attached to a patient profile."""

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_patient_documents",
    )
    title = models.CharField(max_length=200)
    document_type = models.CharField(max_length=60, default="LAB_REPORT")
    file = models.FileField(upload_to="patient_documents/%Y/%m/")
    notes = models.TextField(blank=True)

    class Meta:
        db_table = "patient_documents"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.patient.patient_code})"
