"""Integration tests for OpenAPI schema and Swagger UI endpoints."""
import pytest


@pytest.mark.django_db
def test_openapi_schema_and_swagger_ui_available(api_client, doctor_user):
    api_client.force_authenticate(user=doctor_user)
    schema_res = api_client.get("/api/schema/")
    assert schema_res.status_code == 200
    docs_res = api_client.get("/api/docs/")
    assert docs_res.status_code == 200
