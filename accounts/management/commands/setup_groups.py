from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create staff and admin groups (idempotent)."

    def handle(self, *args, **opts):
        for name in ("staff", "admin"):
            Group.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS("Groups ensured."))
