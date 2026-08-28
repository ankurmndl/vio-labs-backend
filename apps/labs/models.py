from django.db import models
import uuid

class Lab(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    latitude = models.FloatField(null=True, blank=True)   # ✅ ADD
    longitude = models.FloatField(null=True, blank=True)  # ✅ ADD
    dispatch_start_time = models.TimeField(
    default="06:00",
    null=True,
    blank=True,
    )
    fasting_latest_time = models.TimeField(
    default="08:30",
    null=True,
    blank=True,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"
