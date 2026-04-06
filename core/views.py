from datetime import date
from django.shortcuts import render

from .decorators import staff_required
from track_sessions.models import Slot


@staff_required
def dashboard(request):
    slots = Slot.objects.filter(date=date.today()).order_by("start_time")
    return render(request, "core/dashboard.html", {"today_slots": slots})
