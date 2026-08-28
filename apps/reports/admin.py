from django.contrib import admin
from .models import Report

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["title", "booking", "source", "uploaded_by", "created_at"]
    list_filter = ["source"]
