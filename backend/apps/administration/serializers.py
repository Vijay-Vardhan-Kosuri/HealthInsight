"""Serializers for ApplicationSetting."""
from rest_framework import serializers

from .models import ApplicationSetting


class ApplicationSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationSetting
        fields = [
            "id",
            "key",
            "value",
            "category",
            "description",
            "is_sensitive",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_at"]
