import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from drivers.factories import DriverFactory
from track_sessions.factories import SlotFactory
from bookings.factories import BookingFactory
from bookings.models import Booking


@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client


@pytest.mark.django_db
def test_create_booking_post(staff_client):
    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=True)
    resp = staff_client.post(reverse("bookings:book", args=[slot.pk]),
                             {"driver": driver.pk, "amount": "500"})
    assert resp.status_code == 302
    assert Booking.objects.filter(driver=driver, slot=slot).exists()


@pytest.mark.django_db
def test_mark_paid_htmx(staff_client):
    b = BookingFactory()
    resp = staff_client.post(reverse("bookings:mark_paid", args=[b.pk]),
                             {"amount": "500", "method": "cash"},
                             HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    b.refresh_from_db()
    assert b.payment_status == Booking.PaymentStatus.PAID
    assert b.payment_method == Booking.PaymentMethod.CASH
    assert b.paid_at is not None


@pytest.mark.django_db(transaction=True)
def test_cannot_overbook_full_slot(staff_client):
    slot = SlotFactory(capacity=1)
    d1 = DriverFactory(waiver_signed=True)
    d2 = DriverFactory(waiver_signed=True)
    staff_client.post(reverse("bookings:book", args=[slot.pk]), {"driver": d1.pk, "amount": "500"})
    resp = staff_client.post(reverse("bookings:book", args=[slot.pk]), {"driver": d2.pk, "amount": "500"})
    assert resp.status_code == 200
    assert Booking.objects.filter(slot=slot).count() == 1
