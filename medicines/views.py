"""Классовые представления каталога лекарств."""
import re

from django.db.models import Count, Q
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from medication_site.utils import DataMixin
from .forms import MedicineFilterForm, MedicineForm
from .models import Medicine


class MedicineListView(DataMixin, ListView):
    allow_empty = True  # Пустая выборка отображается штатным сообщением шаблона.
    model = Medicine
    template_name = "medicines/medicine_list.html"
    context_object_name = "medicines"
    title_page = "Лекарства"
    extra_context = {"page_description": "Поиск, фильтрация и сортировка каталога препаратов."}

    def get_queryset(self):
        self.filter_form = MedicineFilterForm(self.request.GET or None)
        self.filter_valid = self.filter_form.is_bound and self.filter_form.is_valid()
        self.query = ""
        self.min_dosage = None
        self.sort = "dosage"
        queryset = Medicine.objects.annotate(
            schedule_count=Count("schedules", distinct=True)
        ).exclude(name__exact="")
        if self.filter_valid:
            self.query = self.filter_form.cleaned_data.get("q", "")
            self.min_dosage = self.filter_form.cleaned_data.get("min_dosage")
            self.sort = self.filter_form.cleaned_data.get("sort") or "dosage"
            if self.query:
                escaped_query = re.escape(self.query)
                queryset = queryset.filter(
                    Q(name__iregex=escaped_query) | Q(unit__iregex=escaped_query)
                )
            if self.min_dosage is not None:
                queryset = queryset.filter(dosage__gte=self.min_dosage)
        sort_options = {
            "dosage": "dosage", "-dosage": "-dosage",
            "name": "name", "-name": "-name",
        }
        return queryset.order_by(sort_options.get(self.sort, "dosage"), "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "form": self.filter_form,
            "query": self.query,
            "min_dosage": self.min_dosage if self.min_dosage is not None else "",
            "sort": self.sort,
            "filter_error": self.filter_form.is_bound and not self.filter_valid,
            "medicine_count": (
                self.paginator.count
                if hasattr(self, "paginator")
                else self.get_queryset().count()
            ),
        })
        return self.get_mixin_context(context)


class MedicineDetailView(DataMixin, DetailView):
    model = Medicine
    template_name = "medicines/medicine_detail.html"
    context_object_name = "medicine"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Medicine.objects.annotate(schedule_count=Count("schedules", distinct=True))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=f"Лекарство: {self.object.name}")


class MedicineCreateView(DataMixin, CreateView):
    model = Medicine
    form_class = MedicineForm
    template_name = "medicines/medicine_form.html"
    title_page = "Добавление лекарства"


class MedicineUpdateView(DataMixin, UpdateView):
    model = Medicine
    form_class = MedicineForm
    template_name = "medicines/medicine_form.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    title_page = "Редактирование лекарства"
