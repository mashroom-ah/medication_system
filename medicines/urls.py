from django.urls import path

from . import views

app_name = "medicines"

urlpatterns = [
    path("", views.MedicineListView.as_view(), name="list"),
    path("create/", views.MedicineCreateView.as_view(), name="create"),
    path("<str:slug>/edit/", views.MedicineUpdateView.as_view(), name="update"),
    path("<str:slug>/", views.MedicineDetailView.as_view(), name="detail"),
]
