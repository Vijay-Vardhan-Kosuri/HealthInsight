"""Integration tests for mark-all-read notifications endpoint."""
import pytest
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_mark_all_notifications_read(api_client, doctor_user):
    Notification.objects.create(user=doctor_user, title="N1", message="M1")
    Notification.objects.create(user=doctor_user, title="N2", message="M2")
    api_client.force_authenticate(user=doctor_user)
    res = api_client.post("/api/notifications/mark-all-read/")
    assert res.status_code == 200
    assert res.data["marked_read"] == 2
    assert api_client.get("/api/notifications/unread-count/").data["unread_count"] == 0
