from django.db import models


class Driver(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, unique=True, db_index=True)
    email = models.EmailField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    waiver_signed = models.BooleanField(default=False)
    waiver_signed_date = models.DateField(null=True, blank=True)
    waiver_version = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.phone})"
