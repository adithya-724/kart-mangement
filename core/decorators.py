from functools import wraps

from django.conf import settings
from django.http import HttpResponseForbidden
from django.shortcuts import redirect


def staff_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated:
            return redirect(settings.LOGIN_URL)
        if user.is_superuser or user.groups.filter(name__in=["staff", "admin"]).exists():
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Staff access required.")

    return wrapped
