import pytest
from datetime import date, time, timedelta
from django.core.management import call_command
from track_sessions.models import SlotTemplate, Slot


@pytest.mark.django_db
def test_generate_slots_for_matching_day():
    t = SlotTemplate.objects.create(
        name="All days", start_time=time(10,0), end_time=time(11,0),
        interval_minutes=15, duration_minutes=8, capacity=10, price=500,
        days_of_week=[0,1,2,3,4,5,6], active=True,
    )
    start = date.today()
    call_command("generate_slots", "--days", "1")
    slots = Slot.objects.filter(date=start).order_by("start_time")
    assert slots.count() == 4
    assert slots[0].start_time == time(10,0)


@pytest.mark.django_db
def test_generate_slots_skips_inactive_templates():
    SlotTemplate.objects.create(
        name="Off", start_time=time(10,0), end_time=time(11,0),
        interval_minutes=30, duration_minutes=8, capacity=10, price=500,
        days_of_week=[0,1,2,3,4,5,6], active=False,
    )
    call_command("generate_slots", "--days", "1")
    assert Slot.objects.count() == 0


@pytest.mark.django_db
def test_generate_slots_idempotent():
    SlotTemplate.objects.create(
        name="x", start_time=time(10,0), end_time=time(10,30),
        interval_minutes=15, duration_minutes=8, capacity=10, price=500,
        days_of_week=[0,1,2,3,4,5,6], active=True,
    )
    call_command("generate_slots", "--days", "1")
    call_command("generate_slots", "--days", "1")
    assert Slot.objects.count() == 2  # 10:00 and 10:15
