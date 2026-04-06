import factory

from karts.models import Kart


class KartFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Kart

    number = factory.Sequence(lambda n: n + 1)
