"""Shared utility functions for validation, IP extraction, and formatting."""
from typing import Any

from django.http import HttpRequest


def get_client_ip(request: HttpRequest) -> str:
    """Extract the originating client IP address from request headers."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "0.0.0.0")


def get_user_agent(request: HttpRequest) -> str:
    """Extract a bounded user-agent string for audit records."""
    return (request.META.get("HTTP_USER_AGENT") or "")[:512]


def safe_float(value: Any, default: float | None = None) -> float | None:
    """Safely convert a value to float, returning default on failure."""
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def calculate_bmi(height_cm: float | None, weight_kg: float | None) -> float | None:
    """Compute Body Mass Index rounded to 2 decimal places from cm and kg."""
    if not height_cm or not weight_kg or height_cm <= 0 or weight_kg <= 0:
        return None
    height_m = height_cm / 100.0
    return round(weight_kg / (height_m * height_m), 2)
