"""Helper service for issuing notifications."""
from typing import Any

from .models import Notification


def create_notification(
    *,
    user: Any,
    title: str,
    message: str,
    category: str = Notification.Category.ACCOUNT,
) -> Notification | None:
    """Create a notification for a user if the user is valid."""
    if not user or not getattr(user, "pk", None):
        return None
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        category=category,
    )
