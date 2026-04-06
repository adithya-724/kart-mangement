from django.contrib import admin
from .models import SlotTemplate, Slot


@admin.register(SlotTemplate)
class SlotTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "start_time", "end_time", "capacity", "active")


@admin.register(Slot)
class SlotAdmin(admin.ModelAdmin):
    list_display = ("date", "start_time", "status", "capacity")
    list_filter = ("status", "date")
