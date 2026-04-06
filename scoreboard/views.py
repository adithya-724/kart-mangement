from django.shortcuts import get_object_or_404, render
from track_sessions.models import Slot
from racing.models import SessionEntry


def board(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    return render(request, "scoreboard/board.html", {"slot": slot})


def leaderboard(request, slot_pk):
    slot = get_object_or_404(Slot, pk=slot_pk)
    entries = (SessionEntry.objects.filter(booking__slot=slot)
               .select_related("booking__driver", "kart")
               .order_by("position", "best_lap_ms"))
    return render(request, "scoreboard/_leaderboard.html", {"entries": entries, "slot": slot})
