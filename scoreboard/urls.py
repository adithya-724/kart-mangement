from django.urls import path
from . import views

app_name = "scoreboard"
urlpatterns = [
    path("<int:slot_pk>/", views.board, name="board"),
    path("<int:slot_pk>/leaderboard/", views.leaderboard, name="leaderboard"),
]
