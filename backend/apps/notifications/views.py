"""Views for user-scoped notifications."""
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Notification
from .serializers import NotificationSerializer


class NotificationViewSet(viewsets.ModelViewSet):
    """List, mark read, archive, and delete notifications owned by the current user."""

    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "category"]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notif = self.get_object()
        notif.status = Notification.Status.READ
        notif.read_at = timezone.now()
        notif.save(update_fields=["status", "read_at", "updated_at"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        notif = self.get_object()
        notif.status = Notification.Status.ARCHIVED
        notif.save(update_fields=["status", "updated_at"])
        return Response(NotificationSerializer(notif).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        updated = self.get_queryset().filter(status=Notification.Status.UNREAD).update(
            status=Notification.Status.READ, read_at=timezone.now()
        )
        return Response({"marked_read": updated})

    @action(detail=False, methods=["get"], url_path="unread-count")
    def unread_count(self, request):
        count = self.get_queryset().filter(status=Notification.Status.UNREAD).count()
        return Response({"unread_count": count})
