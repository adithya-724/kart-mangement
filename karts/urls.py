from django.urls import path

from . import views

app_name = "karts"

urlpatterns = [
    path("", views.kart_list, name="list"),
    path("<int:pk>/toggle-maintenance/", views.toggle_maintenance, name="toggle_maintenance"),
]
