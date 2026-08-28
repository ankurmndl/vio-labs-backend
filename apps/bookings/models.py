from django.db import models
import uuid

class Booking(models.Model):
    class Status(models.TextChoices):
        BOOKED = "BOOKED", "Booked"
        ASSIGNED = "ASSIGNED", "Assigned"
        EN_ROUTE = "EN_ROUTE", "En Route"
        COLLECTED = "COLLECTED", "Collected"
        PROCESSING = "PROCESSING", "Processing"
        REPORT_READY = "REPORT_READY", "Report Ready"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class Priority(models.TextChoices):
        NORMAL = "NORMAL", "Normal"
        URGENT = "URGENT", "Urgent"
        STAT = "STAT", "Stat"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="bookings")
    patient = models.ForeignKey("patients.Patient", on_delete=models.CASCADE, related_name="bookings")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.BOOKED)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.NORMAL)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    collection_address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        "users.User", on_delete=models.SET_NULL, null=True,
        related_name="created_bookings",
    )
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    location_source = models.CharField(
        max_length=20,
        choices=[
            ("GPS", "GPS"),
            ("GEOCODED", "Geocoded"),
            ("MANUAL", "Manual"),
        ],
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["lab", "status"]),
            models.Index(fields=["lab", "scheduled_at"]),
            models.Index(fields=["patient"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"Booking {self.id} - {self.patient} ({self.status})"
