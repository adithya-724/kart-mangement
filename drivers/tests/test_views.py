import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group
from drivers.factories import DriverFactory


@pytest.fixture
def staff_client(client, db):
    u = User.objects.create_user("s", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(u)
    client.login(username="s", password="p")
    return client


@pytest.mark.django_db
def test_driver_list_requires_login(client):
    assert client.get(reverse("drivers:list")).status_code == 302


@pytest.mark.django_db
def test_driver_list_renders(staff_client):
    DriverFactory(name="Alpha", phone="111")
    resp = staff_client.get(reverse("drivers:list"))
    assert resp.status_code == 200
    assert b"Alpha" in resp.content


@pytest.mark.django_db
def test_driver_search_by_phone_returns_partial(staff_client):
    DriverFactory(name="Alpha", phone="9876543210")
    DriverFactory(name="Beta", phone="1234567890")
    resp = staff_client.get(reverse("drivers:search") + "?q=9876", HTTP_HX_REQUEST="true")
    assert resp.status_code == 200
    assert b"Alpha" in resp.content
    assert b"Beta" not in resp.content


@pytest.mark.django_db
def test_create_driver_valid(staff_client):
    resp = staff_client.post(reverse("drivers:create"), {
        "name": "New", "phone": "5551234567", "waiver_signed": "on",
    })
    assert resp.status_code == 302
    from drivers.models import Driver
    assert Driver.objects.filter(phone="5551234567").exists()


@pytest.mark.django_db
def test_create_driver_duplicate_phone_rejected(staff_client):
    DriverFactory(phone="5551234567")
    resp = staff_client.post(reverse("drivers:create"), {
        "name": "Dup", "phone": "5551234567",
    })
    assert resp.status_code == 200
    assert b"already exists" in resp.content.lower() or b"unique" in resp.content.lower() or b"error" in resp.content.lower()


@pytest.mark.django_db
def test_profile_page_renders(staff_client):
    d = DriverFactory(name="Zed")
    resp = staff_client.get(reverse("drivers:profile", args=[d.pk]))
    assert resp.status_code == 200
    assert b"Zed" in resp.content
