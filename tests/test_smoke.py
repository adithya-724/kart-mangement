import pytest
from django.core.management import call_command


@pytest.mark.django_db
def test_migrations_apply_clean():
    call_command("migrate", verbosity=0)


def test_check_passes():
    call_command("check")
