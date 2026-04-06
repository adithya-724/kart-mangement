from django.contrib import admin

from .models import Driver


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "waiver_signed", "is_active", "created_at")
    search_fields = ("name", "phone")
    list_filter = ("waiver_signed", "is_active")
