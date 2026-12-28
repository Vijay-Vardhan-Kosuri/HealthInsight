"""Unit tests for create_notification service."""
import pytest
from apps.notifications.models import Notification
from apps.notifications.services import create_notification


@pytest.mark.django_db
def test_create_notification_creates_unread_record(doctor_user):
    notif = create_notification(
        user=doctor_user,
        title="Test Alert",
        message="Check patient vitals.",
        category=Notification.Category.PATIENT,
    )
    assert notif is not None
    assert notif.status == Notification.Status.UNREAD
    assert create_notification(user=None, title="X", message="Y") is None
