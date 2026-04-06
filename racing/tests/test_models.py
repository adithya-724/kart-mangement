import pytest
from django.db import IntegrityError
from bookings.factories import BookingFactory
from racing.models import SessionEntry, LapTime


@pytest.mark.django_db
def test_session_entry_auto_created():
    b = BookingFactory()
    entry = SessionEntry.objects.get(booking=b)
    assert entry.checked_in is False


@pytest.mark.django_db
def test_one_entry_per_booking():
    b = BookingFactory()
    # Signal already created one, so creating another should fail
    with pytest.raises(IntegrityError):
        SessionEntry.objects.create(booking=b)


@pytest.mark.django_db
def test_lap_unique_per_entry():
    b = BookingFactory()
    e = SessionEntry.objects.get(booking=b)
    LapTime.objects.create(session_entry=e, lap_number=1, time_ms=42000)
    with pytest.raises(IntegrityError):
        LapTime.objects.create(session_entry=e, lap_number=1, time_ms=40000)


@pytest.mark.django_db
def test_entry_created_on_booking_save():
    b = BookingFactory()
    assert SessionEntry.objects.filter(booking=b).exists()
