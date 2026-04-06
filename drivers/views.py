from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.decorators import staff_required

from .forms import DriverForm
from .models import Driver


@staff_required
def driver_list(request):
    q = request.GET.get("q", "").strip()
    drivers = Driver.objects.filter(is_active=True)
    if q:
        drivers = drivers.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    return render(request, "drivers/list.html", {"drivers": drivers[:50], "q": q})


@staff_required
def driver_search(request):
    q = request.GET.get("q", "").strip()
    drivers = Driver.objects.filter(is_active=True)
    if q:
        drivers = drivers.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    return render(request, "drivers/_search_results.html", {"drivers": drivers[:20]})


@staff_required
def driver_create(request):
    form = DriverForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        driver = form.save()
        return redirect("drivers:profile", pk=driver.pk)
    return render(request, "drivers/create.html", {"form": form})


@staff_required
def driver_profile(request, pk):
    driver = get_object_or_404(Driver, pk=pk)
    return render(request, "drivers/profile.html", {"driver": driver})
