from django.urls import path

from . import views

app_name = "schedules"

urlpatterns = [
    path("", views.schedules, name="list"),
    path("create/", views.schedule_create, name="create"),
    path("<int:schedule_id>/edit/", views.schedule_update, name="update"),
    path("<int:schedule_id>/", views.schedule_detail, name="detail"),
]
