from django.urls import path

from . import views

app_name = "intakes"

urlpatterns = [
    path("", views.intakes, name="list"),
    path("create/", views.intake_create, name="create"),
    path("<int:intake_id>/skip/", views.intake_mark_skipped, name="skip"),
    path("<int:intake_id>/edit/", views.intake_update, name="update"),
    path("<int:intake_id>/", views.intake_detail, name="detail"),
]
