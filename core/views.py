from django.shortcuts import render

from .decorators import staff_required


@staff_required
def dashboard(request):
    return render(request, "core/dashboard.html", {"today_slots": []})
