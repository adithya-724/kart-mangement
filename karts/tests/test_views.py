import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from karts.factories import KartFactory
from karts.models import Kart


@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client


@pytest.mark.django_db
def test_kart_list_renders(staff_client):
    KartFactory(number=5)
    resp = staff_client.get(reverse("karts:list"))
    assert resp.status_code == 200
    assert b"5" in resp.content


@pytest.mark.django_db
def test_toggle_maintenance_changes_status(staff_client):
    k = KartFactory(number=3)  # starts AVAILABLE
    resp = staff_client.post(reverse("karts:toggle_maintenance", args=[k.pk]), HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    k.refresh_from_db()
    assert k.status == Kart.Status.MAINTENANCE
    # toggle back
    staff_client.post(reverse("karts:toggle_maintenance", args=[k.pk]), HTTP_HX_REQUEST="true")
    k.refresh_from_db()
    assert k.status == Kart.Status.AVAILABLE
