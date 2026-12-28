"""Tests for user notifications, status transitions, and isolation."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_notifications_mark_read_archive_and_isolation(
    api_client, doctor_user, patient_user
):
    n1 = Notification.objects.create(
        user=doctor_user, title="Lab Alert", message="Abnormal glucose", category="PATIENT"
    )
    n2 = Notification.objects.create(
        user=patient_user, title="Portal Ready", message="Welcome", category="ACCOUNT"
    )

    api_client.force_authenticate(user=doctor_user)
    assert api_client.get("/api/notifications/unread-count/").data["unread_count"] == 1
    assert api_client.post(f"/api/notifications/{n1.id}/mark-read/").data["status"] == "READ"
    assert api_client.post(f"/api/notifications/{n1.id}/archive/").data["status"] == "ARCHIVED"
    # Cannot access another user's notification
    assert api_client.get(f"/api/notifications/{n2.id}/").status_code == 404
