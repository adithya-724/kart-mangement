from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from core.decorators import staff_required

from .models import Kart


@staff_required
def kart_list(request):
    return render(request, "karts/list.html", {"karts": Kart.objects.all()})


@staff_required
@require_POST
def toggle_maintenance(request, pk):
    k = get_object_or_404(Kart, pk=pk)
    if k.status == Kart.Status.MAINTENANCE:
        k.status = Kart.Status.AVAILABLE
    elif k.status == Kart.Status.AVAILABLE:
        k.status = Kart.Status.MAINTENANCE
    k.save()
    return render(request, "karts/_row.html", {"k": k})
