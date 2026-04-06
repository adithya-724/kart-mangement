import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from bookings.factories import BookingFactory
from karts.factories import KartFactory
from track_sessions.factories import SlotFactory
from racing.models import SessionEntry


@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client


@pytest.mark.django_db
def test_run_page_renders(staff_client):
    slot = SlotFactory()
    BookingFactory(slot=slot)
    resp = staff_client.get(reverse("racing:run", args=[slot.pk]))
    assert resp.status_code == 200


@pytest.mark.django_db
def test_assign_kart_htmx(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    kart = KartFactory()
    resp = staff_client.post(reverse("racing:assign_kart", args=[entry.pk]),
                             {"kart": kart.pk}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    entry.refresh_from_db()
    assert entry.kart == kart


@pytest.mark.django_db
def test_cannot_assign_same_kart_twice_in_slot(staff_client):
    slot = SlotFactory(capacity=5)
    b1 = BookingFactory(slot=slot)
    b2 = BookingFactory(slot=slot)
    e1 = SessionEntry.objects.get(booking=b1)
    e2 = SessionEntry.objects.get(booking=b2)
    kart = KartFactory()
    staff_client.post(reverse("racing:assign_kart", args=[e1.pk]), {"kart": kart.pk}, HTTP_HX_REQUEST="true")
    resp = staff_client.post(reverse("racing:assign_kart", args=[e2.pk]), {"kart": kart.pk}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_checkin_entry(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:checkin", args=[entry.pk]), HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    entry.refresh_from_db()
    assert entry.checked_in is True


@pytest.mark.django_db
def test_add_laps_paste_multi(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:add_laps", args=[entry.pk]),
                             {"laps": "42.18\n41.90\n42.05"}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    entry.refresh_from_db()
    assert entry.laps.count() == 3
    assert entry.best_lap_ms == 41900  # 41.90 s


@pytest.mark.django_db
def test_lap_time_must_be_positive(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:add_laps", args=[entry.pk]),
                             {"laps": "0\n-1"}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_positions_computed_across_slot(staff_client):
    slot = SlotFactory(capacity=3)
    b1 = BookingFactory(slot=slot); b2 = BookingFactory(slot=slot)
    e1 = SessionEntry.objects.get(booking=b1); e2 = SessionEntry.objects.get(booking=b2)
    staff_client.post(reverse("racing:add_laps", args=[e1.pk]), {"laps": "43.0"}, HTTP_HX_REQUEST="true")
    staff_client.post(reverse("racing:add_laps", args=[e2.pk]), {"laps": "42.0"}, HTTP_HX_REQUEST="true")
    e1.refresh_from_db(); e2.refresh_from_db()
    assert e2.position == 1
    assert e1.position == 2


@pytest.mark.django_db
def test_finalize_session_locks_slot(staff_client):
    slot = SlotFactory()
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    staff_client.post(reverse("racing:add_laps", args=[entry.pk]), {"laps": "42.1"}, HTTP_HX_REQUEST="true")
    resp = staff_client.post(reverse("racing:finalize", args=[slot.pk]))
    assert resp.status_code == 302
    slot.refresh_from_db()
    assert slot.status == "finalized"


@pytest.mark.django_db
def test_lap_entry_rejected_after_finalize(staff_client):
    from track_sessions.models import Slot
    slot = SlotFactory(status=Slot.Status.FINALIZED)
    b = BookingFactory(slot=slot)
    entry = SessionEntry.objects.get(booking=b)
    resp = staff_client.post(reverse("racing:add_laps", args=[entry.pk]), {"laps": "42.1"}, HTTP_HX_REQUEST="true")
    assert resp.status_code == 409
