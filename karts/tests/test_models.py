import pytest
from django.db import IntegrityError
from karts.models import Kart


@pytest.mark.django_db
def test_kart_defaults():
    k = Kart.objects.create(number=1)
    assert k.status == Kart.Status.AVAILABLE


@pytest.mark.django_db
def test_kart_number_unique():
    Kart.objects.create(number=1)
    with pytest.raises(IntegrityError):
        Kart.objects.create(number=1)


@pytest.mark.django_db
def test_kart_str():
    k = Kart.objects.create(number=7)
    assert "7" in str(k)
