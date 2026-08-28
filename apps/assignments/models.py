# from django.db import models
# import uuid

# class Assignment(models.Model):
#     class Status(models.TextChoices):
#         PENDING = "PENDING", "Pending"
#         ACCEPTED = "ACCEPTED", "Accepted"
#         EN_ROUTE = "EN_ROUTE", "En Route"
#         COMPLETED = "COMPLETED", "Completed"
#         DECLINED = "DECLINED", "Declined"

#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     booking = models.ForeignKey(
#         "bookings.Booking", on_delete=models.CASCADE, related_name="assignments"
#     )
#     phlebotomist = models.ForeignKey(
#         "users.User", on_delete=models.CASCADE, related_name="assignments",
#         limit_choices_to={"role": "PHLEBOTOMIST"},
#     )
#     status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
#     assigned_at = models.DateTimeField(auto_now_add=True)
#     completed_at = models.DateTimeField(null=True, blank=True)
#     notes = models.TextField(blank=True)

#     class Meta:
#         ordering = ["-assigned_at"]

#     def __str__(self):
#         return f"Assignment {self.id} - {self.phlebotomist} -> {self.booking}"

from django.db import models
import uuid


class Assignment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACCEPTED = "ACCEPTED", "Accepted"
        EN_ROUTE = "EN_ROUTE", "En Route"
        COMPLETED = "COMPLETED", "Completed"
        DECLINED = "DECLINED", "Declined"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # 🔥 ADD THIS (CRITICAL)
    lab = models.ForeignKey(
        "labs.Lab",
        on_delete=models.CASCADE,
        related_name="assignments"
    )

    booking = models.ForeignKey(
        "bookings.Booking",
        on_delete=models.CASCADE,
        related_name="assignments"
    )

    phlebotomist = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="assignments",
        limit_choices_to={"role": "PHLEBOTOMIST"},
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    assigned_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-assigned_at"]

    def __str__(self):
        return f"Assignment {self.id} - {self.phlebotomist} -> {self.booking}"