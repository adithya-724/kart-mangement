import pytest
from django.contrib.auth.models import Group, User
from django.urls import reverse


@pytest.mark.django_db
def test_dashboard_requires_login(client):
    resp = client.get(reverse("core:dashboard"))
    assert resp.status_code == 302


@pytest.mark.django_db
def test_dashboard_ok_for_staff(client):
    user = User.objects.create_user("u", password="p")
    Group.objects.get_or_create(name="staff")[0].user_set.add(user)
    client.login(username="u", password="p")
    resp = client.get(reverse("core:dashboard"))
    assert resp.status_code == 200
