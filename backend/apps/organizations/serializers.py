"""Serializers for organizations and departments."""
from rest_framework import serializers

from .models import Department, Organization


class DepartmentSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)

    class Meta:
        model = Department
        fields = [
            "id",
            "organization",
            "organization_name",
            "name",
            "code",
            "head_name",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class OrganizationSerializer(serializers.ModelSerializer):
    department_count = serializers.IntegerField(source="departments.count", read_only=True)

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "code",
            "organization_type",
            "email",
            "phone",
            "address",
            "city",
            "state",
            "country",
            "retention_days",
            "is_active",
            "department_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
