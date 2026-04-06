from django.db.models.signals import post_save
from django.dispatch import receiver
from bookings.models import Booking
from .models import SessionEntry


@receiver(post_save, sender=Booking)
def create_session_entry(sender, instance, created, **kwargs):
    if created:
        SessionEntry.objects.get_or_create(booking=instance)
