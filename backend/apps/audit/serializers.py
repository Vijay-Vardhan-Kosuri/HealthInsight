"""Serializers for AuditLog records."""
from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(
        source="organization.name", read_only=True, default=""
    )

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user",
            "user_email",
            "user_role",
            "organization",
            "organization_name",
            "action",
            "resource_type",
            "resource_id",
            "outcome",
            "ip_address",
            "user_agent",
            "request_method",
            "request_path",
            "details",
            "timestamp",
        ]
        read_only_fields = fields
