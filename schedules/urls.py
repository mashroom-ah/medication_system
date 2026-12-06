from django.urls import path

from . import views

app_name = "schedules"

urlpatterns = [
    path("", views.ScheduleListView.as_view(), name="list"),
    path("create/", views.ScheduleCreateView.as_view(), name="create"),
    path("<int:schedule_id>/edit/", views.ScheduleUpdateView.as_view(), name="update"),
    path("<int:schedule_id>/", views.ScheduleDetailView.as_view(), name="detail"),
]
