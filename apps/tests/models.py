from django.db import models
import uuid

class Test(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lab = models.ForeignKey("labs.Lab", on_delete=models.CASCADE, related_name="test_catalog")
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    sample_type = models.CharField(max_length=100, blank=True, help_text="e.g., Blood, Urine")
    requires_fasting = models.BooleanField(default=False)
    turnaround_hours = models.PositiveIntegerField(null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        # unique_together = [("lab", "code")]
        constraints = [
            models.UniqueConstraint(
                fields=["lab", "code"],
                name="unique_test_code_per_lab",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

class BookingTest(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    booking = models.ForeignKey(
        "bookings.Booking",
        on_delete=models.CASCADE,
        related_name="booking_tests"
    )

    test = models.ForeignKey(
        "tests.Test",
        on_delete=models.CASCADE,
        related_name="test_bookings"
    )

    quantity = models.PositiveIntegerField(default=1)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # unique_together = ["booking", "test"]
        constraints = [
            models.UniqueConstraint(
                fields=["booking", "test"],
                name="unique_test_per_booking",
            )
        ]