"""Serializers for authentication, profile management, MFA, and user administration."""
import secrets

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.rbac.models import Role, UserRole

from .models import LoginHistory, User


class UserSummarySerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    organization_name = serializers.CharField(
        source="organization.name", read_only=True, default=""
    )
    department_name = serializers.CharField(
        source="department.name", read_only=True, default=""
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "job_title",
            "license_number",
            "organization",
            "organization_name",
            "department",
            "department_name",
            "is_active",
            "is_verified",
            "mfa_enabled",
            "roles",
            "permissions",
            "last_login",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "is_verified",
            "mfa_enabled",
            "last_login",
            "created_at",
        ]

    def get_roles(self, obj: User) -> list[str]:
        return obj.get_role_codes()

    def get_permissions(self, obj: User) -> list[str]:
        return obj.get_permission_codes()


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    username = serializers.CharField(max_length=150, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    phone = serializers.CharField(max_length=30, required=False, allow_blank=True)

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if User.objects.filter(email=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def validate(self, attrs: dict) -> dict:
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        validate_password(attrs["password"])
        return attrs


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    otp_code = serializers.CharField(required=False, allow_blank=True)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs: dict) -> dict:
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        validate_password(attrs["new_password"])
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs: dict) -> dict:
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        validate_password(attrs["new_password"])
        return attrs


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone", "job_title", "license_number"]


class AdminUserCreateUpdateSerializer(serializers.ModelSerializer):
    username = serializers.CharField(max_length=150, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=False, min_length=8)
    role_codes = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False,
    )
    roles = serializers.SerializerMethodField(read_only=True)
    full_name = serializers.CharField(read_only=True)
    organization_name = serializers.CharField(
        source="organization.name", read_only=True, default=""
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "password",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "job_title",
            "license_number",
            "organization",
            "organization_name",
            "department",
            "is_active",
            "is_verified",
            "mfa_enabled",
            "role_codes",
            "roles",
            "last_login",
            "created_at",
        ]
        read_only_fields = ["id", "mfa_enabled", "last_login", "created_at"]

    def get_roles(self, obj: User) -> list[str]:
        return obj.get_role_codes()

    def create(self, validated_data: dict) -> User:
        password = validated_data.pop("password", None)
        role_codes = validated_data.pop("role_codes", ["patient"])
        user = User.objects.create_user(
            email=validated_data.pop("email"),
            password=password or secrets.token_urlsafe(16),
            **validated_data,
        )
        self._assign_roles(user, role_codes)
        return user

    def update(self, instance: User, validated_data: dict) -> User:
        password = validated_data.pop("password", None)
        role_codes = validated_data.pop("role_codes", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        if password:
            instance.set_password(password)
        instance.save()
        if role_codes is not None:
            self._assign_roles(instance, role_codes)
        return instance

    def _assign_roles(self, user: User, role_codes: list[str]) -> None:
        roles = Role.objects.filter(code__in=role_codes, is_active=True)
        UserRole.objects.filter(user=user).delete()
        request = self.context.get("request")
        assigned_by = request.user if request and request.user.is_authenticated else None
        UserRole.objects.bulk_create(
            [UserRole(user=user, role=role, assigned_by=assigned_by) for role in roles]
        )


class LoginHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginHistory
        fields = [
            "id",
            "email_attempted",
            "ip_address",
            "user_agent",
            "success",
            "failure_reason",
            "created_at",
        ]
