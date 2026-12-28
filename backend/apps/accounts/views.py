"""Authentication, MFA, profile, and user management API views."""
from typing import Any

import pyotp
from common.permissions import (
    ROLE_HOSPITAL_ADMIN,
    ROLE_PATIENT,
    ROLE_SUPER_ADMIN,
    user_has_role,
)
from common.utils import get_client_ip, get_user_agent
from django.conf import settings
from django.contrib.auth import authenticate
from django.core.mail import send_mail
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.models import AuditLog
from apps.audit.services import record_audit_event
from apps.rbac.models import Role, UserRole

from .models import EmailVerificationToken, LoginHistory, PasswordResetToken, User
from .serializers import (
    AdminUserCreateUpdateSerializer,
    ChangePasswordSerializer,
    LoginHistorySerializer,
    LoginSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserSummarySerializer,
)


class RegisterView(APIView):
    """Public self-registration endpoint creating a Patient account by default."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = User.objects.create_user(
            email=data["email"],
            username=data.get("username") or data["email"].split("@")[0],
            password=data["password"],
            first_name=data["first_name"],
            last_name=data["last_name"],
            phone=data.get("phone", ""),
            is_active=True,
            is_verified=False,
        )
        patient_role = Role.objects.filter(code=ROLE_PATIENT).first()
        if patient_role:
            UserRole.objects.get_or_create(user=user, role=patient_role)

        ver_token = EmailVerificationToken.issue_for_user(user)
        send_mail(
            subject="Verify your HealthInsight account",
            message=f"Your verification token is: {ver_token.token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )

        record_audit_event(
            request=request,
            user=user,
            action="USER_REGISTERED",
            resource_type="User",
            resource_id=str(user.id),
        )
        return Response(
            {
                "message": "Registration successful. Please verify your email address.",
                "user": UserSummarySerializer(user).data,
                "verification_token": ver_token.token if settings.DEBUG else None,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Authenticate user with email/password (+ optional TOTP MFA) and return JWT tokens."""

    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]
        otp_code = serializer.validated_data.get("otp_code", "").strip()

        ip_address = get_client_ip(request)
        user_agent = get_user_agent(request)

        existing_user = User.objects.filter(email=email).first()
        if existing_user and existing_user.is_locked:
            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="Account temporarily locked due to repeated failed attempts.",
            )
            record_audit_event(
                request=request,
                user=existing_user,
                action="LOGIN_FAILED_LOCKED",
                resource_type="Auth",
                outcome=AuditLog.Outcome.DENIED,
            )
            return Response(
                {
                    "error": {
                        "code": "account_locked",
                        "message": "Account is temporarily locked. Please try again later.",
                    }
                },
                status=status.HTTP_423_LOCKED,
            )

        if existing_user and not existing_user.is_active:
            return Response(
                {
                    "error": {
                        "code": "account_inactive",
                        "message": "This account has been deactivated. Contact your administrator.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        user = authenticate(request, email=email, password=password)
        if user is None:
            if existing_user:
                existing_user.record_failed_login()
            LoginHistory.objects.create(
                user=existing_user,
                email_attempted=email,
                ip_address=ip_address,
                user_agent=user_agent,
                success=False,
                failure_reason="Invalid email or password.",
            )
            record_audit_event(
                request=request,
                user=existing_user,
                user_email=email,
                action="LOGIN_FAILED",
                resource_type="Auth",
                outcome=AuditLog.Outcome.FAILURE,
            )
            return Response(
                {
                    "error": {
                        "code": "invalid_credentials",
                        "message": "Invalid email or password.",
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active:
            return Response(
                {
                    "error": {
                        "code": "account_inactive",
                        "message": "This account has been deactivated. Contact your administrator.",
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        if user.mfa_enabled:
            if not otp_code:
                return Response(
                    {"mfa_required": True, "message": "Multi-factor authentication code required."},
                    status=status.HTTP_200_OK,
                )
            totp = pyotp.TOTP(user.mfa_secret)
            if not totp.verify(otp_code, valid_window=1):
                return Response(
                    {
                        "error": {
                            "code": "invalid_mfa_code",
                            "message": "Invalid authentication code.",
                        }
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )

        user.reset_failed_logins(ip_address=ip_address)
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])

        refresh = RefreshToken.for_user(user)
        LoginHistory.objects.create(
            user=user,
            email_attempted=email,
            ip_address=ip_address,
            user_agent=user_agent,
            success=True,
        )
        record_audit_event(
            request=request,
            user=user,
            action="USER_LOGIN",
            resource_type="Auth",
            resource_id=str(user.id),
        )

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSummarySerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """Blacklist refresh token and record logout audit event."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        record_audit_event(
            request=request,
            action="USER_LOGOUT",
            resource_type="Auth",
            resource_id=str(request.user.id),
        )
        return Response({"message": "Logged out successfully."}, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    """Issue a password reset token and email it to the user."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        user = User.objects.filter(email=email, is_active=True).first()
        token_value = None
        if user:
            reset_token = PasswordResetToken.issue_for_user(user)
            token_value = reset_token.token
            send_mail(
                subject="HealthInsight Password Reset",
                message=f"Use this token to reset your password: {reset_token.token}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
            record_audit_event(
                request=request,
                user=user,
                action="PASSWORD_RESET_REQUESTED",
                resource_type="Auth",
                resource_id=str(user.id),
            )
        return Response(
            {
                "message": "If an account exists for that email, reset instructions have been sent.",
                "debug_token": token_value if settings.DEBUG else None,
            }
        )


class PasswordResetConfirmView(APIView):
    """Confirm password reset using a valid token."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_str = serializer.validated_data["token"]
        reset_token = PasswordResetToken.objects.select_related("user").filter(token=token_str).first()
        if not reset_token or not reset_token.is_valid:
            return Response(
                {"error": {"code": "invalid_token", "message": "Invalid or expired reset token."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = reset_token.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        reset_token.used_at = timezone.now()
        reset_token.save(update_fields=["used_at", "updated_at"])

        record_audit_event(
            request=request,
            user=user,
            action="PASSWORD_RESET_COMPLETED",
            resource_type="Auth",
            resource_id=str(user.id),
        )
        return Response({"message": "Password has been reset successfully."})


class EmailVerifyView(APIView):
    """Verify user email address using verification token."""

    permission_classes = [AllowAny]

    def post(self, request):
        token_str = request.data.get("token", "")
        ver = EmailVerificationToken.objects.select_related("user").filter(token=token_str).first()
        if not ver or ver.verified_at is not None or ver.expires_at <= timezone.now():
            return Response(
                {"error": {"code": "invalid_token", "message": "Invalid or expired verification token."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        ver.verified_at = timezone.now()
        ver.save(update_fields=["verified_at", "updated_at"])
        ver.user.is_verified = True
        ver.user.save(update_fields=["is_verified", "updated_at"])
        return Response({"message": "Email verified successfully."})


class ProfileView(APIView):
    """Retrieve or update the currently authenticated user's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_audit_event(
            request=request,
            action="PROFILE_UPDATED",
            resource_type="User",
            resource_id=str(request.user.id),
        )
        return Response(UserSummarySerializer(request.user).data)


class ChangePasswordView(APIView):
    """Change password for the currently authenticated user."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.check_password(serializer.validated_data["current_password"]):
            return Response(
                {"error": {"code": "wrong_password", "message": "Current password is incorrect."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password", "updated_at"])
        record_audit_event(
            request=request,
            action="PASSWORD_CHANGED",
            resource_type="User",
            resource_id=str(request.user.id),
        )
        return Response({"message": "Password changed successfully."})


class MFASetupView(APIView):
    """Generate a TOTP secret and provisioning URI for MFA enrollment."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        secret = pyotp.random_base32()
        request.user.mfa_secret = secret
        request.user.save(update_fields=["mfa_secret", "updated_at"])
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(
            name=request.user.email,
            issuer_name=settings.MFA_ISSUER_NAME,
        )
        return Response({"secret": secret, "provisioning_uri": uri})


class MFAVerifyView(APIView):
    """Verify a TOTP code and enable MFA on the user account."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        code = str(request.data.get("otp_code", "")).strip()
        if not request.user.mfa_secret:
            return Response(
                {"error": {"code": "mfa_not_initialized", "message": "Run MFA setup first."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        totp = pyotp.TOTP(request.user.mfa_secret)
        if not totp.verify(code, valid_window=1):
            return Response(
                {"error": {"code": "invalid_mfa_code", "message": "Invalid OTP code."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.mfa_enabled = True
        request.user.save(update_fields=["mfa_enabled", "updated_at"])
        record_audit_event(
            request=request,
            action="MFA_ENABLED",
            resource_type="User",
            resource_id=str(request.user.id),
        )
        return Response({"message": "MFA enabled successfully.", "mfa_enabled": True})


class MFADisableView(APIView):
    """Disable MFA on the user account after verifying password."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        password = request.data.get("password", "")
        if not request.user.check_password(password):
            return Response(
                {"error": {"code": "wrong_password", "message": "Password verification failed."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.mfa_enabled = False
        request.user.mfa_secret = ""
        request.user.save(update_fields=["mfa_enabled", "mfa_secret", "updated_at"])
        record_audit_event(
            request=request,
            action="MFA_DISABLED",
            resource_type="User",
            resource_id=str(request.user.id),
        )
        return Response({"message": "MFA disabled.", "mfa_enabled": False})


class LoginHistoryListView(generics.ListAPIView):
    """List login history for the current user (or all for Super Admin)."""

    serializer_class = LoginHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if user_has_role(self.request.user, ROLE_SUPER_ADMIN):
            return LoginHistory.objects.all()
        return LoginHistory.objects.filter(user=self.request.user)


class UserViewSet(viewsets.ModelViewSet):
    """Administrative user management with RBAC and organization isolation."""

    serializer_class = AdminUserCreateUpdateSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["email", "username", "first_name", "last_name", "job_title"]
    filterset_fields = ["is_active", "is_verified", "organization", "department"]

    def check_permissions(self, request):
        super().check_permissions(request)
        if not user_has_role(request.user, ROLE_SUPER_ADMIN, ROLE_HOSPITAL_ADMIN):
            self.permission_denied(
                request, message="Only administrators can access user management."
            )

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related("organization", "department").all()
        if user_has_role(user, ROLE_SUPER_ADMIN):
            return qs
        if user.organization_id:
            return qs.filter(organization_id=user.organization_id)
        return qs.none()

    def _ensure_not_modifying_super_admin(self, target_user: User, actor: Any) -> None:
        if user_has_role(target_user, ROLE_SUPER_ADMIN) and not user_has_role(actor, ROLE_SUPER_ADMIN):
            self.permission_denied(
                self.request,
                message="Hospital Administrators cannot modify Super Admin accounts.",
            )

    def perform_create(self, serializer):
        actor = self.request.user
        role_codes = serializer.validated_data.get("role_codes", [])
        if ROLE_SUPER_ADMIN in role_codes and not user_has_role(actor, ROLE_SUPER_ADMIN):
            self.permission_denied(
                self.request, message="Only Super Admins can assign the Super Admin role."
            )
        if not user_has_role(actor, ROLE_SUPER_ADMIN) and actor.organization_id:
            instance = serializer.save(organization=actor.organization)
        else:
            instance = serializer.save()
        record_audit_event(
            request=self.request,
            action="CREATE_USER",
            resource_type="User",
            resource_id=str(instance.id),
            details={"email": instance.email},
        )

    def perform_update(self, serializer):
        target = self.get_object()
        self._ensure_not_modifying_super_admin(target, self.request.user)
        role_codes = serializer.validated_data.get("role_codes", [])
        if ROLE_SUPER_ADMIN in role_codes and not user_has_role(self.request.user, ROLE_SUPER_ADMIN):
            self.permission_denied(
                self.request, message="Only Super Admins can assign the Super Admin role."
            )
        instance = serializer.save()
        record_audit_event(
            request=self.request,
            action="UPDATE_USER",
            resource_type="User",
            resource_id=str(instance.id),
        )

    def perform_destroy(self, instance: User):
        self._ensure_not_modifying_super_admin(instance, self.request.user)
        if instance.pk == self.request.user.pk:
            from rest_framework.exceptions import ValidationError

            raise ValidationError("You cannot delete your own account.")
        uid = str(instance.id)
        super().perform_destroy(instance)
        record_audit_event(
            request=self.request,
            action="DELETE_USER",
            resource_type="User",
            resource_id=uid,
        )

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        target = self.get_object()
        self._ensure_not_modifying_super_admin(target, request.user)
        target.is_active = True
        target.locked_until = None
        target.failed_login_attempts = 0
        target.save(update_fields=["is_active", "locked_until", "failed_login_attempts", "updated_at"])
        record_audit_event(
            request=request,
            action="ACTIVATE_USER",
            resource_type="User",
            resource_id=str(target.id),
        )
        return Response(AdminUserCreateUpdateSerializer(target).data)

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        target = self.get_object()
        self._ensure_not_modifying_super_admin(target, request.user)
        if target.pk == request.user.pk:
            return Response(
                {"error": {"code": "self_deactivate", "message": "Cannot deactivate your own account."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target.is_active = False
        target.save(update_fields=["is_active", "updated_at"])
        record_audit_event(
            request=request,
            action="DEACTIVATE_USER",
            resource_type="User",
            resource_id=str(target.id),
        )
        return Response(AdminUserCreateUpdateSerializer(target).data)

    @action(detail=True, methods=["post"], url_path="assign-roles")
    def assign_roles(self, request, pk=None):
        target = self.get_object()
        self._ensure_not_modifying_super_admin(target, request.user)
        role_codes = request.data.get("role_codes", [])
        if ROLE_SUPER_ADMIN in role_codes and not user_has_role(request.user, ROLE_SUPER_ADMIN):
            self.permission_denied(request, message="Only Super Admins can assign Super Admin role.")
        roles = Role.objects.filter(code__in=role_codes, is_active=True)
        UserRole.objects.filter(user=target).delete()
        UserRole.objects.bulk_create(
            [UserRole(user=target, role=r, assigned_by=request.user) for r in roles]
        )
        record_audit_event(
            request=request,
            action="ASSIGN_USER_ROLES",
            resource_type="User",
            resource_id=str(target.id),
            details={"roles": list(roles.values_list("code", flat=True))},
        )
        return Response(AdminUserCreateUpdateSerializer(target).data)
