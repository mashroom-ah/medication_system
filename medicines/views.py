"""Каталог лекарств: формы фильтрации, создание и редактирование препаратов."""
import re

from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MedicineFilterForm, MedicineForm
from .models import Medicine


def medicines(request):
    form = MedicineFilterForm(request.GET or None)
    form_valid = form.is_bound and form.is_valid()
    queryset = Medicine.objects.annotate(
        schedule_count=Count("schedules", distinct=True)
    ).exclude(name__exact="")
    query = ""
    min_dosage = None
    sort = "dosage"
    if form_valid:
        query = form.cleaned_data.get("q", "")
        min_dosage = form.cleaned_data.get("min_dosage")
        sort = form.cleaned_data.get("sort") or "dosage"
        if query:
            escaped_query = re.escape(query)
            queryset = queryset.filter(
                Q(name__iregex=escaped_query) | Q(unit__iregex=escaped_query)
            )
        if min_dosage is not None:
            queryset = queryset.filter(dosage__gte=min_dosage)
    sort_options = {
        "dosage": "dosage", "-dosage": "-dosage",
        "name": "name", "-name": "-name",
    }
    queryset = queryset.order_by(sort_options.get(sort, "dosage"), "id")
    paginator = Paginator(queryset, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))
    return render(request, "medicines/medicine_list.html", {
        "medicines": page_obj.object_list,
        "page_obj": page_obj,
        "form": form,
        "query": query,
        "min_dosage": min_dosage if min_dosage is not None else "",
        "sort": sort,
        "filter_error": form.is_bound and not form_valid,
    })


def medicine_detail(request, slug):
    medicine = get_object_or_404(
        Medicine.objects.annotate(schedule_count=Count("schedules", distinct=True)),
        slug=slug,
    )
    return render(request, "medicines/medicine_detail.html", {"medicine": medicine})


def medicine_create(request):
    if request.method == "POST":
        form = MedicineForm(request.POST, request.FILES)
        if form.is_valid():
            medicine = form.save()
            return redirect(medicine.get_absolute_url())
    else:
        form = MedicineForm()
    return render(request, "medicines/medicine_form.html", {"form": form})


def medicine_update(request, slug):
    medicine = get_object_or_404(Medicine, slug=slug)
    if request.method == "POST":
        form = MedicineForm(request.POST, request.FILES, instance=medicine)
        if form.is_valid():
            form.save()
            return redirect(medicine.get_absolute_url())
    else:
        form = MedicineForm(instance=medicine)
    return render(request, "medicines/medicine_form.html", {
        "form": form, "medicine": medicine,
    })
