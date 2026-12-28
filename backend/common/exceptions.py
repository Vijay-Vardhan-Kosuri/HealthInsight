"""Consistent API exception handling for HealthInsight."""
import logging
from typing import Any

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """Normalize DRF and Django exceptions into a structured JSON error envelope."""
    if isinstance(exc, DjangoPermissionDenied):
        return Response(
            {
                "error": {
                    "code": "permission_denied",
                    "message": str(exc) or "You do not have permission to perform this action.",
                    "details": None,
                }
            },
            status=status.HTTP_403_FORBIDDEN,
        )

    if isinstance(exc, Http404):
        return Response(
            {
                "error": {
                    "code": "not_found",
                    "message": "The requested resource was not found.",
                    "details": None,
                }
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    response = exception_handler(exc, context)
    if response is not None:
        code = getattr(exc, "default_code", "api_error")
        if isinstance(response.data, dict) and "detail" in response.data:
            message = str(response.data["detail"])
            details = None
        else:
            message = "Request validation or processing failed."
            details = response.data
        response.data = {
            "error": {
                "code": str(code),
                "message": message,
                "details": details,
            }
        }
        return response

    if not isinstance(exc, APIException):
        logger.exception("Unhandled server exception in API view", exc_info=exc)
        return Response(
            {
                "error": {
                    "code": "internal_server_error",
                    "message": "An unexpected server error occurred.",
                    "details": None,
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return None
