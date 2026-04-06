import pytest
from django.contrib.auth.models import Group
from django.core.management import call_command


@pytest.mark.django_db
def test_setup_groups_creates_staff_and_admin():
    call_command("setup_groups")
    assert Group.objects.filter(name="staff").exists()
    assert Group.objects.filter(name="admin").exists()


@pytest.mark.django_db
def test_setup_groups_is_idempotent():
    call_command("setup_groups")
    call_command("setup_groups")
    assert Group.objects.filter(name="staff").count() == 1
