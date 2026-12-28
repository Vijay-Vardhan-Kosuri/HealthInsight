"""Serializers for Notification records."""
from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            "id",
            "title",
            "message",
            "category",
            "status",
            "read_at",
            "created_at",
        ]
        read_only_fields = ["id", "read_at", "created_at"]
