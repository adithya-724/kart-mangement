from datetime import date, datetime, timedelta, time
from django.core.management.base import BaseCommand
from track_sessions.models import SlotTemplate, Slot


class Command(BaseCommand):
    help = "Generate concrete Slot rows from active SlotTemplates (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=14)

    def handle(self, *args, days, **opts):
        today = date.today()
        templates = SlotTemplate.objects.filter(active=True)
        created = 0
        for offset in range(days):
            d = today + timedelta(days=offset)
            weekday = d.weekday()
            for t in templates:
                if weekday not in t.days_of_week:
                    continue
                cursor = datetime.combine(d, t.start_time)
                end = datetime.combine(d, t.end_time)
                while cursor < end:
                    _, was_created = Slot.objects.get_or_create(
                        date=d, start_time=cursor.time(),
                        defaults=dict(
                            duration_minutes=t.duration_minutes,
                            capacity=t.capacity, price=t.price, template=t,
                        ),
                    )
                    if was_created:
                        created += 1
                    cursor += timedelta(minutes=t.interval_minutes)
        self.stdout.write(self.style.SUCCESS(f"Created {created} slots."))
