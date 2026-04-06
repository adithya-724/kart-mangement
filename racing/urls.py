from django.urls import path
from . import views

app_name = "racing"
urlpatterns = [
    path("slot/<int:slot_pk>/run/", views.run, name="run"),
    path("entry/<int:pk>/assign-kart/", views.assign_kart, name="assign_kart"),
    path("entry/<int:pk>/checkin/", views.checkin, name="checkin"),
    path("entry/<int:pk>/laps/", views.add_laps, name="add_laps"),
    path("slot/<int:slot_pk>/finalize/", views.finalize, name="finalize"),
]
