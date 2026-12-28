"""Serializers for RBAC roles, permissions, and permission matrix updates."""
from rest_framework import serializers

from .models import Permission, Role, RolePermission


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description", "created_at"]
        read_only_fields = ["id", "created_at"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()
    permission_codes = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False,
    )
    user_count = serializers.IntegerField(source="role_users.count", read_only=True)

    class Meta:
        model = Role
        fields = [
            "id",
            "code",
            "name",
            "description",
            "is_system_role",
            "is_active",
            "permissions",
            "permission_codes",
            "user_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_system_role", "created_at", "updated_at"]

    def get_permissions(self, obj: Role) -> list:
        perms = Permission.objects.filter(permission_roles__role=obj).order_by("module", "code")
        return list(PermissionSerializer(perms, many=True).data)

    def create(self, validated_data: dict) -> Role:
        perm_codes = validated_data.pop("permission_codes", [])
        role = Role.objects.create(**validated_data)
        self._sync_permissions(role, perm_codes)
        return role

    def update(self, instance: Role, validated_data: dict) -> Role:
        perm_codes = validated_data.pop("permission_codes", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if perm_codes is not None:
            self._sync_permissions(instance, perm_codes)
        return instance

    def _sync_permissions(self, role: Role, perm_codes: list[str]) -> None:
        perms = Permission.objects.filter(code__in=perm_codes)
        RolePermission.objects.filter(role=role).delete()
        request = self.context.get("request")
        granted_by = request.user if request and request.user.is_authenticated else None
        RolePermission.objects.bulk_create(
            [RolePermission(role=role, permission=p, granted_by=granted_by) for p in perms]
        )
