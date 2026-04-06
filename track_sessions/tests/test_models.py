import pytest
from datetime import date, time
from django.db import IntegrityError
from track_sessions.models import SlotTemplate, Slot


@pytest.mark.django_db
def test_create_template():
    t = SlotTemplate.objects.create(
        name="Weekday", start_time=time(10,0), end_time=time(22,0),
        interval_minutes=15, duration_minutes=8, capacity=10,
        price=500, days_of_week=[0,1,2,3,4], active=True,
    )
    assert t.pk is not None


@pytest.mark.django_db
def test_slot_unique_date_start_time():
    Slot.objects.create(date=date(2026,4,5), start_time=time(10,0),
                        duration_minutes=8, capacity=10, price=500)
    with pytest.raises(IntegrityError):
        Slot.objects.create(date=date(2026,4,5), start_time=time(10,0),
                            duration_minutes=8, capacity=10, price=500)


@pytest.mark.django_db
def test_slot_default_status_scheduled():
    s = Slot.objects.create(date=date(2026,4,5), start_time=time(11,0),
                            duration_minutes=8, capacity=10, price=500)
    assert s.status == Slot.Status.SCHEDULED
