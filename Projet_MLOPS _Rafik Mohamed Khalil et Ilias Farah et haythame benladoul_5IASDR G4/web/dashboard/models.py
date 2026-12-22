from django.conf import settings
from django.db import models


class MobilePairingCode(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField(db_index=True)


class LabRun(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    category = models.CharField(max_length=80)
    mode = models.CharField(max_length=16)
    inputs = models.JSONField()
    result = models.JSONField()

    class Meta:
        ordering = ["-created_at", "-pk"]
