"""
Populate dummy data for testing.
Run: uv run manage.py shell < populate_dummy.py
"""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kartmgmt.settings')
django.setup()

from datetime import date, time, timedelta, datetime
from django.contrib.auth.models import User, Group
from drivers.models import Driver
from karts.models import Kart
from track_sessions.models import Slot, SlotTemplate
from bookings.models import Booking
from racing.models import SessionEntry, LapTime

print("Creating dummy data...")

# Create staff user
staff_group, _ = Group.objects.get_or_create(name="staff")
user, _ = User.objects.get_or_create(username="staff1", defaults={"is_staff": True})
user.set_password("staff123")
user.save()
staff_group.user_set.add(user)
print(f"✓ Staff user: staff1 / staff123")

# Create karts
for i in range(1, 6):
    Kart.objects.get_or_create(number=i, defaults={"status": Kart.Status.AVAILABLE})
print(f"✓ Created 5 karts (#1-#5)")

# Create drivers
drivers_data = [
    {"name": "Max Verstappen", "phone": "9990000001", "waiver_signed": True, "waiver_signed_date": date.today()},
    {"name": "Lewis Hamilton", "phone": "9990000002", "waiver_signed": True, "waiver_signed_date": date.today()},
    {"name": "Charles Leclerc", "phone": "9990000003", "waiver_signed": True, "waiver_signed_date": date.today()},
    {"name": "Lando Norris", "phone": "9990000004", "waiver_signed": True, "waiver_signed_date": date.today()},
    {"name": "Fernando Alonso", "phone": "9990000005", "waiver_signed": True, "waiver_signed_date": date.today()},
]
drivers = []
for d in drivers_data:
    driver, _ = Driver.objects.get_or_create(phone=d["phone"], defaults=d)
    drivers.append(driver)
print(f"✓ Created {len(drivers)} drivers")

# Create slot template if not exists
template, _ = SlotTemplate.objects.get_or_create(
    name="Weekend Special",
    defaults={
        "start_time": time(10, 0),
        "end_time": time(12, 0),
        "interval_minutes": 30,
        "duration_minutes": 10,
        "capacity": 10,
        "price": 500,
        "days_of_week": [0, 1, 2, 3, 4, 5, 6],
        "active": True,
    }
)

# Create today's slots
from track_sessions.management.commands.generate_slots import Command
from io import StringIO
from django.core.management import call_command
out = StringIO()
call_command("generate_slots", "--days", "1", stdout=out)
print(f"✓ {out.getvalue().strip()}")

# Get today's slots and create bookings with lap times
slots = Slot.objects.filter(date=date.today()).order_by("start_time")[:3]
for i, slot in enumerate(slots):
    # Create bookings
    for j, driver in enumerate(drivers[:3]):
        try:
            booking, created = Booking.objects.get_or_create(
                driver=driver,
                slot=slot,
                defaults={"amount": 500, "payment_status": Booking.PaymentStatus.PAID, "created_by": user}
            )
            if created:
                # Get the auto-created session entry
                entry = SessionEntry.objects.get(booking=booking)
                entry.checked_in = True
                entry.checked_in_at = datetime.now()
                entry.kart = Kart.objects.get(number=j+1)
                entry.save()
                
                # Add some lap times
                lap_times = [42.5, 41.8, 42.1, 41.5] if j == 0 else [43.2, 42.9, 43.0] if j == 1 else [44.0, 43.8]
                for lap_num, lap_time in enumerate(lap_times, 1):
                    LapTime.objects.create(
                        session_entry=entry,
                        lap_number=lap_num,
                        time_ms=int(lap_time * 1000)
                    )
                # Recalculate best lap
                entry.best_lap_ms = min(int(t * 1000) for t in lap_times)
                entry.save()
        except Exception as e:
            pass
    print(f"✓ Slot {slot.start_time}: 3 bookings with lap times")

# Finalize one slot
if slots:
    slots[0].status = Slot.Status.FINALIZED
    slots[0].save()
    print(f"✓ Finalized slot: {slots[0].start_time}")

print("\n" + "="*50)
print("DUMMY DATA CREATED!")
print("="*50)
print(f"\nLogin: staff1 / staff123")
print(f"\nScoreboard URL:")
if slots:
    print(f"http://127.0.0.1:8000/scoreboard/{slots[0].id}/")
print("\nDashboard: http://127.0.0.1:8000/staff/")
