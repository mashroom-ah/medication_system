from django.urls import path

from . import views

app_name = "intakes"

urlpatterns = [
    path("", views.IntakeListView.as_view(), name="list"),
    path("create/", views.IntakeCreateView.as_view(), name="create"),
    path("<int:intake_id>/skip/", views.intake_mark_skipped, name="skip"),
    path("<int:intake_id>/edit/", views.IntakeUpdateView.as_view(), name="update"),
    path("<int:intake_id>/", views.IntakeDetailView.as_view(), name="detail"),
]
