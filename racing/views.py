from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.db import transaction
from django.utils import timezone
from core.decorators import staff_required
from track_sessions.models import Slot
from karts.models import Kart
from .forms import LapsForm
from .models import LapTime, SessionEntry


def _available_karts_for_slot(slot):
    taken = SessionEntry.objects.filter(booking__slot=slot, kart__isnull=False).values_list("kart_id", flat=True)
    return Kart.objects.filter(status=Kart.Status.AVAILABLE).exclude(pk__in=taken)


def _recompute_entry_and_positions(entry):
    laps = list(entry.laps.all())
    if laps:
        entry.best_lap_ms = min(l.time_ms for l in laps)
        entry.total_time_ms = sum(l.time_ms for l in laps)
    entry.save()
    # recompute positions for all entries in the same slot
    slot = entry.booking.slot
    entries = list(SessionEntry.objects.filter(booking__slot=slot, best_lap_ms__isnull=False)
                   .order_by("best_lap_ms"))
    for i, e in enumerate(entries, start=1):
        if e.position != i:
            e.position = i
            e.save(update_fields=["position"])


@staff_required
def run(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    entries = SessionEntry.objects.filter(booking__slot=slot).select_related("booking__driver", "kart")
    available = _available_karts_for_slot(slot)
    return render(request, "racing/run.html", {"slot": slot, "entries": entries, "available": available})


@staff_required
@require_POST
def assign_kart(request, pk):
    entry = get_object_or_404(SessionEntry, pk=pk)
    kart_id = request.POST.get("kart")
    with transaction.atomic():
        kart = Kart.objects.select_for_update().get(pk=kart_id)
        # Check not taken in same slot
        clash = SessionEntry.objects.filter(booking__slot=entry.booking.slot, kart=kart).exclude(pk=entry.pk).exists()
        if clash or kart.status != Kart.Status.AVAILABLE:
            return HttpResponseBadRequest("Kart not available for this slot.")
        entry.kart = kart
        entry.save()
    return render(request, "racing/_entry_row.html", {"e": entry, "available": _available_karts_for_slot(entry.booking.slot)})


@staff_required
@require_POST
def checkin(request, pk):
    entry = get_object_or_404(SessionEntry, pk=pk)
    entry.checked_in = True
    entry.checked_in_at = timezone.now()
    entry.save()
    return render(request, "racing/_entry_row.html", {"e": entry, "available": _available_karts_for_slot(entry.booking.slot)})


@staff_required
@require_POST
def add_laps(request, pk):
    entry = get_object_or_404(SessionEntry, pk=pk)
    if entry.booking.slot.status == Slot.Status.FINALIZED:
        from django.http import HttpResponse
        return HttpResponse(status=409)
    form = LapsForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest(form.errors.as_text())
    with transaction.atomic():
        last = entry.laps.order_by("-lap_number").first()
        next_n = (last.lap_number if last else 0) + 1
        for ms in form.cleaned_data["laps"]:
            LapTime.objects.create(session_entry=entry, lap_number=next_n, time_ms=ms)
            next_n += 1
        _recompute_entry_and_positions(entry)
    return render(request, "racing/_entry_row.html", {"e": entry, "available": _available_karts_for_slot(entry.booking.slot)})


@staff_required
@require_POST
def finalize(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    slot.status = Slot.Status.FINALIZED
    slot.save()
    return redirect("racing:run", slot_pk=slot.pk)
