from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/staff/", permanent=False)),
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("staff/", include("core.urls")),
    path("staff/drivers/", include("drivers.urls")),
    path("staff/karts/", include("karts.urls")),
    path("staff/bookings/", include("bookings.urls")),
    path("staff/racing/", include("racing.urls")),
    path("scoreboard/", include("scoreboard.urls")),
]
