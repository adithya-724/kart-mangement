import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from track_sessions.factories import SlotFactory
from drivers.factories import DriverFactory
from karts.factories import KartFactory
from bookings.models import Booking
from racing.models import SessionEntry


@pytest.mark.django_db
def test_full_ops_flow(client):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")

    slot = SlotFactory()
    driver = DriverFactory(waiver_signed=True)
    kart = KartFactory()

    # 1. Book
    resp = client.post(reverse("bookings:book", args=[slot.pk]),
                       {"driver": driver.pk, "amount": "500"})
    assert resp.status_code == 302
    b = Booking.objects.get(driver=driver, slot=slot)

    # 2. Mark paid
    client.post(reverse("bookings:mark_paid", args=[b.pk]),
                {"amount": "500", "method": "cash"}, HTTP_HX_REQUEST="true")
    b.refresh_from_db(); assert b.payment_status == "paid"

    # 3. Check in
    entry = SessionEntry.objects.get(booking=b)
    client.post(reverse("racing:checkin", args=[entry.pk]), HTTP_HX_REQUEST="true")

    # 4. Assign kart
    client.post(reverse("racing:assign_kart", args=[entry.pk]), {"kart": kart.pk}, HTTP_HX_REQUEST="true")

    # 5. Enter laps
    client.post(reverse("racing:add_laps", args=[entry.pk]), {"laps": "42.5\n42.1\n42.3"}, HTTP_HX_REQUEST="true")
    entry.refresh_from_db()
    assert entry.best_lap_ms == 42100
    assert entry.position == 1

    # 6. Finalize
    client.post(reverse("racing:finalize", args=[slot.pk]))
    slot.refresh_from_db(); assert slot.status == "finalized"

    # 7. Scoreboard shows the driver
    resp = client.get(reverse("scoreboard:leaderboard", args=[slot.pk]))
    assert driver.name.encode() in resp.content
