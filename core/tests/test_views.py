import pytest
from datetime import date
from django.urls import reverse
from django.contrib.auth.models import User, Group


@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("u", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="u", password="p")
    return client


@pytest.mark.django_db
def test_dashboard_requires_login(client):
    resp = client.get(reverse("core:dashboard"))
    assert resp.status_code == 302


@pytest.mark.django_db
def test_dashboard_ok_for_staff(staff_client):
    resp = staff_client.get(reverse("core:dashboard"))
    assert resp.status_code == 200


@pytest.mark.django_db
def test_dashboard_shows_today_slots(staff_client):
    from track_sessions.factories import SlotFactory
    SlotFactory(date=date.today())
    resp = staff_client.get(reverse("core:dashboard"))
    assert b"10:00" in resp.content
