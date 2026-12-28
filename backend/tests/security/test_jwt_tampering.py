"""Security tests for JWT authentication token tampering."""
import pytest


@pytest.mark.django_db
def test_tampered_jwt_token_is_rejected(api_client):
    api_client.credentials(HTTP_AUTHORIZATION="Bearer invalid.jwt.token")
    res = api_client.get("/api/auth/me/")
    assert res.status_code == 401
