import pytest
from django.urls import reverse
from django.contrib.auth.models import User, Group


@pytest.mark.django_db
def test_login_page_renders(client):
    response = client.get(reverse("login"))
    assert response.status_code == 200
    assert b"username" in response.content.lower() or b"Username" in response.content


@pytest.mark.django_db
def test_staff_user_can_login(client):
    user = User.objects.create_user("alice", password="pass12345")
    Group.objects.get_or_create(name="staff")[0].user_set.add(user)
    ok = client.login(username="alice", password="pass12345")
    assert ok
