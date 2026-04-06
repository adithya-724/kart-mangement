import factory
from racing.models import SessionEntry
from bookings.factories import BookingFactory


class SessionEntryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SessionEntry
    booking = factory.SubFactory(BookingFactory)
