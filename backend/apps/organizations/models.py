"""Models for healthcare organizations and clinical departments."""
from common.models import UUIDTimeStampedModel
from django.db import models


class Organization(UUIDTimeStampedModel):
    """Represents a hospital, clinic, or healthcare network."""

    class OrganizationType(models.TextChoices):
        HOSPITAL = "HOSPITAL", "Hospital"
        CLINIC = "CLINIC", "Clinic"
        DIAGNOSTIC_CENTER = "DIAGNOSTIC_CENTER", "Diagnostic Center"
        RESEARCH_INSTITUTE = "RESEARCH_INSTITUTE", "Research Institute"

    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=40, unique=True, db_index=True)
    organization_type = models.CharField(
        max_length=32,
        choices=OrganizationType.choices,
        default=OrganizationType.HOSPITAL,
    )
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="India")
    retention_days = models.PositiveIntegerField(default=2555)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "organizations"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code", "is_active"]),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class Department(UUIDTimeStampedModel):
    """Clinical or operational department within an Organization."""

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="departments",
    )
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=40, db_index=True)
    head_name = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        db_table = "departments"
        ordering = ["organization__name", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "code"],
                name="unique_department_code_per_org",
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} - {self.organization.code}"
