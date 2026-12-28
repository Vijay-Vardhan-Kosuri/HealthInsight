"""Development settings for HealthInsight."""
from .base import *  # noqa: F401, F403
from .base import ALLOWED_HOSTS as _BASE_ALLOWED_HOSTS

DEBUG = True

ALLOWED_HOSTS = _BASE_ALLOWED_HOSTS or ["localhost", "127.0.0.1", "0.0.0.0"]
