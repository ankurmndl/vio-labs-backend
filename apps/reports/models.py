from django.db import models
import uuid

def report_upload_path(instance, filename):
    return f"reports/{instance.booking.lab_id}/{instance.booking_id}/{filename}"

class Report(models.Model):
    class Source(models.TextChoices):
        LAB = "LAB", "Lab"
        EXTERNAL = "EXTERNAL", "External"
        AUTO = "AUTO", "Auto-generated"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    booking = models.ForeignKey(
        "bookings.Booking", on_delete=models.CASCADE, related_name="reports"
    )
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to=report_upload_path)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.LAB)
    notes = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(
        "users.User", on_delete=models.SET_NULL, null=True, related_name="uploaded_reports"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
