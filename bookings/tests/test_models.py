import pytest
from django.db import IntegrityError
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory
from bookings.models import Booking


@pytest.mark.django_db
def test_create_booking():
    b = Booking.objects.create(driver=DriverFactory(), slot=SlotFactory(), amount=500)
    assert b.payment_status == Booking.PaymentStatus.UNPAID


@pytest.mark.django_db
def test_unique_driver_slot():
    d, s = DriverFactory(), SlotFactory()
    Booking.objects.create(driver=d, slot=s, amount=500)
    with pytest.raises(IntegrityError):
        Booking.objects.create(driver=d, slot=s, amount=500)
