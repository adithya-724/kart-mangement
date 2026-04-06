import pytest
from django.db import IntegrityError

from drivers.models import Driver


@pytest.mark.django_db
def test_create_driver_with_required_fields():
    d = Driver.objects.create(name="Ada", phone="9876543210")
    assert d.pk is not None
    assert d.is_active is True
    assert d.waiver_signed is False


@pytest.mark.django_db
def test_phone_is_unique():
    Driver.objects.create(name="A", phone="111")
    with pytest.raises(IntegrityError):
        Driver.objects.create(name="B", phone="111")


@pytest.mark.django_db
def test_str_representation():
    d = Driver.objects.create(name="Ada", phone="999")
    assert "Ada" in str(d)
