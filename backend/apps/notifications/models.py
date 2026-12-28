"""Notification model supporting UNREAD, READ, and ARCHIVED states."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models


class Notification(UUIDTimeStampedModel):
    """User-scoped notification for clinical, administrative, and system events."""

    class Category(models.TextChoices):
        PATIENT = "PATIENT", "Patient"
        ADMIN = "ADMIN", "Administrative"
        REPORT = "REPORT", "Report"
        TASK = "TASK", "Background Task"
        SECURITY = "SECURITY", "Security"
        ACCOUNT = "ACCOUNT", "Account"

    class Status(models.TextChoices):
        UNREAD = "UNREAD", "Unread"
        READ = "READ", "Read"
        ARCHIVED = "ARCHIVED", "Archived"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.ACCOUNT)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.UNREAD, db_index=True
    )
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "status"]),
        ]

    def __str__(self) -> str:
        return f"{self.user.email} - {self.title} ({self.status})"
