import pytest
from django.urls import reverse
from track_sessions.factories import SlotFactory
from bookings.factories import BookingFactory
from racing.models import SessionEntry


@pytest.mark.django_db
def test_scoreboard_public_no_login_required(client):
    slot = SlotFactory()
    resp = client.get(reverse("scoreboard:board", args=[slot.pk]))
    assert resp.status_code == 200


@pytest.mark.django_db
def test_leaderboard_fragment_sorted_by_best_lap(client):
    slot = SlotFactory()
    b1 = BookingFactory(slot=slot); b2 = BookingFactory(slot=slot)
    e1 = SessionEntry.objects.get(booking=b1); e2 = SessionEntry.objects.get(booking=b2)
    e1.best_lap_ms = 43000; e1.position = 2; e1.save()
    e2.best_lap_ms = 42000; e2.position = 1; e2.save()
    resp = client.get(reverse("scoreboard:leaderboard", args=[slot.pk]))
    assert resp.status_code == 200
    content = resp.content.decode()
    assert content.index(b2.driver.name) < content.index(b1.driver.name)
