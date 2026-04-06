import factory
from bookings.models import Booking
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory


class BookingFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Booking
    driver = factory.SubFactory(DriverFactory)
    slot = factory.SubFactory(SlotFactory)
    amount = 500
