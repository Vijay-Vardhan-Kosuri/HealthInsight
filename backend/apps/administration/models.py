"""ApplicationSetting model for configurable platform and retention settings."""
from common.models import UUIDTimeStampedModel
from django.conf import settings
from django.db import models


class ApplicationSetting(UUIDTimeStampedModel):
    """Key-value configuration store managed by Super Admins."""

    key = models.CharField(max_length=120, unique=True, db_index=True)
    value = models.JSONField(default=dict)
    category = models.CharField(max_length=60, default="GENERAL", db_index=True)
    description = models.TextField(blank=True)
    is_sensitive = models.BooleanField(default=False)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "application_settings"
        ordering = ["category", "key"]

    def __str__(self) -> str:
        return f"{self.category}:{self.key}"
