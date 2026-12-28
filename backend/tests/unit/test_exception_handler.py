"""Unit tests for custom API exception handler."""
from common.exceptions import custom_exception_handler
from django.core.exceptions import PermissionDenied
from django.http import Http404


def test_custom_exception_handler_normalizes_django_exceptions():
    res_403 = custom_exception_handler(PermissionDenied("Denied"), {})
    assert res_403.status_code == 403
    assert res_403.data["error"]["code"] == "permission_denied"

    res_404 = custom_exception_handler(Http404(), {})
    assert res_404.status_code == 404
    assert res_404.data["error"]["code"] == "not_found"
