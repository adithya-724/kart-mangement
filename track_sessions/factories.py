import factory
from datetime import date, time
from track_sessions.models import Slot, SlotTemplate


class SlotFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Slot
    date = factory.LazyFunction(date.today)
    start_time = time(10, 0)
    duration_minutes = 8
    capacity = 10
    price = 500
