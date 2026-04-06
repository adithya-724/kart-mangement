from django.urls import path
from . import views

app_name = "bookings"
urlpatterns = [
    path("slot/<int:slot_pk>/book/", views.book_slot, name="book"),
    path("<int:pk>/mark-paid/", views.mark_paid, name="mark_paid"),
]
