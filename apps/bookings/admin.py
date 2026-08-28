from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["id", "patient", "lab", "status", "priority", "scheduled_at", "created_at"]
    list_filter = ["status", "priority", "lab"]
    search_fields = ["patient__first_name", "patient__last_name"]
