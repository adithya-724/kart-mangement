from django.contrib import admin

from .models import Kart, MaintenanceLog


@admin.register(Kart)
class KartAdmin(admin.ModelAdmin):
    list_display = ("number", "status", "created_at")
    list_filter = ("status",)


admin.site.register(MaintenanceLog)
