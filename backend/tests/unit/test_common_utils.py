"""Unit tests for common utility helpers."""
from common.utils import calculate_bmi, get_client_ip, safe_float
from django.test import RequestFactory


def test_common_utils():
    assert calculate_bmi(180, 81) == 25.0
    assert calculate_bmi(0, 81) is None
    assert safe_float("12.5") == 12.5
    assert safe_float("bad", default=0.0) == 0.0

    rf = RequestFactory()
    req = rf.get("/", HTTP_X_FORWARDED_FOR="10.0.0.5, 10.0.0.6")
    assert get_client_ip(req) == "10.0.0.5"
