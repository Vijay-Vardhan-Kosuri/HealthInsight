"""URL routing for /api/settings/."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ApplicationSettingViewSet

router = DefaultRouter()
router.register(r"", ApplicationSettingViewSet, basename="application-setting")

urlpatterns = [
    path("", include(router.urls)),
]
