"""User profile model for ELVN.TEE accounts."""
from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    phone = models.CharField(max_length=24, blank=True)
    default_address = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Profile({self.user.username})"
