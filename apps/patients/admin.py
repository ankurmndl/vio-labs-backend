from django.contrib import admin
from .models import Patient

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ["first_name", "last_name", "lab", "gender", "phone", "created_at"]
    list_filter = ["lab", "gender"]
    search_fields = ["first_name", "last_name", "phone", "email"]
