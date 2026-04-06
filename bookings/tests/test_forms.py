import pytest
from datetime import date, timedelta
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory
from bookings.factories import BookingFactory
from bookings.forms import BookingForm


@pytest.mark.django_db
def test_form_rejects_full_slot():
    slot = SlotFactory(capacity=1)
    BookingFactory(slot=slot)
    form = BookingForm({"driver": DriverFactory().pk, "amount": "500"}, slot=slot)
    assert not form.is_valid()
    assert "capacity" in str(form.errors).lower() or "full" in str(form.errors).lower()


@pytest.mark.django_db
def test_form_rejects_past_slot():
    past_slot = SlotFactory(date=date.today() - timedelta(days=1))
    form = BookingForm({"driver": DriverFactory().pk, "amount": "500"}, slot=past_slot)
    assert not form.is_valid()
    assert "past" in str(form.errors).lower()


@pytest.mark.django_db
def test_form_warns_on_missing_waiver_without_override():
    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=False)
    form = BookingForm({"driver": driver.pk, "amount": "500"}, slot=slot)
    assert not form.is_valid()
    assert "waiver" in str(form.errors).lower()


@pytest.mark.django_db
def test_form_allows_missing_waiver_with_override():
    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=False)
    form = BookingForm({"driver": driver.pk, "amount": "500", "waiver_override": "on"}, slot=slot)
    assert form.is_valid(), form.errors
