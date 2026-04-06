from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone
from core.decorators import staff_required
from track_sessions.models import Slot
from .forms import BookingForm
from .models import Booking


@staff_required
def book_slot(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    if request.method == "POST":
        with transaction.atomic():
            slot = Slot.objects.select_for_update().get(pk=slot_pk)
            form = BookingForm(request.POST, slot=slot)
            if form.is_valid():
                try:
                    b = form.save(commit=False)
                    b.created_by = request.user
                    b.save()
                    return redirect("core:dashboard")
                except IntegrityError:
                    form.add_error(None, "This driver is already booked for this slot.")
    else:
        form = BookingForm(slot=slot)
    return render(request, "bookings/book.html", {"form": form, "slot": slot})


@staff_required
@require_POST
def mark_paid(request, pk):
    b = get_object_or_404(Booking, pk=pk)
    b.amount = request.POST.get("amount", b.amount)
    b.payment_method = request.POST.get("method", "cash")
    b.payment_status = Booking.PaymentStatus.PAID
    b.paid_at = timezone.now()
    b.save()
    # If called from racing page (has session entry), return racing row
    if hasattr(b, 'entry'):
        from racing.views import _available_karts_for_slot
        return render(request, "racing/_entry_row.html", {
            "e": b.entry,
            "available": _available_karts_for_slot(b.slot)
        })
    return render(request, "bookings/_row.html", {"b": b})
