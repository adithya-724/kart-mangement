from django.urls import path

from . import views

app_name = "drivers"

urlpatterns = [
    path("", views.driver_list, name="list"),
    path("search/", views.driver_search, name="search"),
    path("new/", views.driver_create, name="create"),
    path("<int:pk>/", views.driver_profile, name="profile"),
]
