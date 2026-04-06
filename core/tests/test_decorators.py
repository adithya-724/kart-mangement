import pytest
from django.contrib.auth.models import User, Group
from django.http import HttpResponse
from django.test import RequestFactory
from core.decorators import staff_required


def make_view():
    @staff_required
    def view(request):
        return HttpResponse("ok")
    return view


@pytest.mark.django_db
def test_staff_required_redirects_anonymous():
    rf = RequestFactory()
    req = rf.get("/staff/")
    from django.contrib.auth.models import AnonymousUser
    req.user = AnonymousUser()
    resp = make_view()(req)
    assert resp.status_code == 302


@pytest.mark.django_db
def test_staff_required_allows_staff_group_member():
    user = User.objects.create_user("bob", password="x")
    Group.objects.get_or_create(name="staff")[0].user_set.add(user)
    rf = RequestFactory()
    req = rf.get("/staff/")
    req.user = user
    resp = make_view()(req)
    assert resp.status_code == 200


@pytest.mark.django_db
def test_staff_required_forbids_non_staff():
    user = User.objects.create_user("carol", password="x")
    rf = RequestFactory()
    req = rf.get("/staff/")
    req.user = user
    resp = make_view()(req)
    assert resp.status_code == 403
