from django.urls import path

from . import views

app_name = "medicines"

urlpatterns = [
    path("", views.medicines, name="list"),
    path("create/", views.medicine_create, name="create"),
    path("<str:slug>/edit/", views.medicine_update, name="update"),
    path("<str:slug>/", views.medicine_detail, name="detail"),
]
