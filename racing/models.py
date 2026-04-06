from django.db import models


class SessionEntry(models.Model):
    booking = models.OneToOneField("bookings.Booking", on_delete=models.CASCADE, related_name="entry")
    kart = models.ForeignKey("karts.Kart", null=True, blank=True, on_delete=models.PROTECT)
    checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    position = models.PositiveIntegerField(null=True, blank=True)
    best_lap_ms = models.PositiveIntegerField(null=True, blank=True)
    total_time_ms = models.PositiveIntegerField(null=True, blank=True)


class LapTime(models.Model):
    session_entry = models.ForeignKey(SessionEntry, on_delete=models.CASCADE, related_name="laps")
    lap_number = models.PositiveIntegerField()
    time_ms = models.PositiveIntegerField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("session_entry", "lap_number")]
        ordering = ["lap_number"]
