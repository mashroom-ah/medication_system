"""Классовые представления истории фактических приёмов."""
import re

from django.db.models import Q
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.shortcuts import get_object_or_404, redirect

from medication_site.utils import DataMixin
from .forms import IntakeFilterForm, IntakeForm
from .models import Intake


class IntakeListView(DataMixin, ListView):
    allow_empty = True  # Пустая выборка отображается штатным сообщением шаблона.
    model = Intake
    template_name = "intakes/intake_list.html"
    context_object_name = "intakes"
    title_page = "История приёмов"
    extra_context = {"page_description": "История фактических приёмов лекарств."}

    def get_queryset(self):
        self.filter_form = IntakeFilterForm(self.request.GET or None)
        self.filter_valid = self.filter_form.is_bound and self.filter_form.is_valid()
        self.query = self.status = self.user_id = self.medicine_id = ""
        self.intake_date = ""
        self.sort = "-date"
        queryset = Intake.objects.select_related("schedule__user", "schedule__medicine")
        if self.filter_valid:
            intake_date = self.filter_form.cleaned_data.get("date")
            self.query = self.filter_form.cleaned_data.get("q", "")
            self.status = self.filter_form.cleaned_data.get("status", "")
            user = self.filter_form.cleaned_data.get("user")
            medicine = self.filter_form.cleaned_data.get("medicine")
            self.user_id = user.pk if user else ""
            self.medicine_id = medicine.pk if medicine else ""
            self.sort = self.filter_form.cleaned_data.get("sort") or "-date"
            self.intake_date = intake_date.isoformat() if intake_date else ""
            if intake_date:
                queryset = queryset.for_date(intake_date)
            if user:
                queryset = queryset.filter(schedule__user=user)
            if medicine:
                queryset = queryset.filter(schedule__medicine=medicine)
            if self.query:
                escaped_query = re.escape(self.query)
                queryset = queryset.filter(
                    Q(schedule__medicine__name__iregex=escaped_query)
                    | Q(schedule__user__name__iregex=escaped_query)
                )
            if self.status:
                queryset = queryset.filter(status=self.status)
        sort_options = {
            "-date": "-intake_date", "date": "intake_date",
            "user": "schedule__user__name", "medicine": "schedule__medicine__name",
        }
        return queryset.order_by(sort_options.get(self.sort, "-intake_date"), "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "form": self.filter_form,
            "intake_date": self.intake_date,
            "query": self.query,
            "status": self.status,
            "user_id": self.user_id,
            "medicine_id": self.medicine_id,
            "sort": self.sort,
            "filter_error": self.filter_form.is_bound and not self.filter_valid,
        })
        return self.get_mixin_context(context)


class IntakeDetailView(DataMixin, DetailView):
    model = Intake
    template_name = "intakes/intake_detail.html"
    context_object_name = "intake"
    pk_url_kwarg = "intake_id"

    def get_queryset(self):
        return Intake.objects.select_related("schedule__user", "schedule__medicine")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=f"Запись о приёме № {self.object.pk}")


class IntakeCreateView(DataMixin, CreateView):
    model = Intake
    form_class = IntakeForm
    template_name = "intakes/intake_form.html"
    title_page = "Регистрация приёма лекарства"

    def get_initial(self):
        initial = super().get_initial()
        initial.setdefault("intake_date", timezone.localdate())
        return initial

    def get_success_url(self):
        return reverse_lazy("intakes:detail", kwargs={"intake_id": self.object.pk})


class IntakeUpdateView(DataMixin, UpdateView):
    model = Intake
    form_class = IntakeForm
    template_name = "intakes/intake_form.html"
    pk_url_kwarg = "intake_id"
    title_page = "Редактирование записи о приёме"

    def get_success_url(self):
        return reverse_lazy("intakes:detail", kwargs={"intake_id": self.object.pk})


@require_POST
def intake_mark_skipped(request, intake_id):
    """Помечает запись как пропущенную, не удаляя историю приёма."""
    item = get_object_or_404(Intake, pk=intake_id)
    item.status = Intake.Status.SKIPPED
    item.save(update_fields=["status"])
    return redirect("intakes:detail", intake_id=item.pk)
