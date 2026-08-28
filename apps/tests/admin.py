from django.contrib import admin
from .models import Test

@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "lab", "sample_type", "price", "is_active"]
    list_filter = ["lab", "is_active", "sample_type"]
    search_fields = ["name", "code"]
