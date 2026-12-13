"""Авторизованные представления истории приёмов с проверкой владельца."""
import re
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from medication_site.utils import DataMixin
from .forms import IntakeFilterForm, IntakeForm
from .models import Intake


def visible_intakes(user):
    qs = Intake.objects.select_related("schedule__user", "schedule__medicine", "schedule__created_by")
    if user.has_perm("schedules.view_all_schedules"):
        return qs
    return qs.filter(schedule__created_by=user)


def editable_intakes(user):
    qs = Intake.objects.select_related("schedule__user", "schedule__medicine")
    if user.has_perm("schedules.change_all_schedules"):
        return qs
    return qs.filter(schedule__created_by=user)


class IntakeListView(LoginRequiredMixin, DataMixin, ListView):
    allow_empty = True
    model = Intake
    template_name = "intakes/intake_list.html"
    context_object_name = "intakes"
    title_page = "История приёмов"
    extra_context = {"page_description": "История выполнения ваших расписаний."}

    def get_queryset(self):
        self.filter_form = IntakeFilterForm(self.request.GET or None)
        self.filter_valid = self.filter_form.is_bound and self.filter_form.is_valid()
        self.query = self.status = self.medicine_id = self.intake_date = ""
        self.sort = "-date"
        qs = visible_intakes(self.request.user)
        if self.filter_valid:
            data = self.filter_form.cleaned_data
            date = data.get("date")
            self.query, self.status = data.get("q", ""), data.get("status", "")
            medicine = data.get("medicine")
            self.medicine_id = medicine.pk if medicine else ""
            self.sort = data.get("sort") or "-date"
            self.intake_date = date.isoformat() if date else ""
            if date:
                qs = qs.for_date(date)
            if medicine:
                qs = qs.filter(schedule__medicine=medicine)
            if self.query:
                q = re.escape(self.query)
                qs = qs.filter(Q(schedule__medicine__name__iregex=q) | Q(schedule__user__name__iregex=q))
            if self.status:
                qs = qs.filter(status=self.status)
        ordering = {"-date": "-intake_date", "date": "intake_date", "medicine": "schedule__medicine__name"}
        return qs.order_by(ordering.get(self.sort, "-intake_date"), "-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"form": self.filter_form, "intake_date": self.intake_date, "query": self.query, "status": self.status, "medicine_id": self.medicine_id, "sort": self.sort, "filter_error": self.filter_form.is_bound and not self.filter_valid})
        return self.get_mixin_context(context)


class IntakeDetailView(LoginRequiredMixin, DataMixin, DetailView):
    model = Intake
    template_name = "intakes/intake_detail.html"
    context_object_name = "intake"
    pk_url_kwarg = "intake_id"
    def get_queryset(self):
        return visible_intakes(self.request.user)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(context, title=f"Запись о приёме № {self.object.pk}")


class IntakeCreateView(LoginRequiredMixin, DataMixin, CreateView):
    model = Intake
    form_class = IntakeForm
    template_name = "intakes/intake_form.html"
    title_page = "Регистрация приёма лекарства"
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs(); kwargs["user"] = self.request.user; return kwargs
    def get_initial(self):
        initial = super().get_initial(); initial.setdefault("intake_date", timezone.localdate()); return initial
    def get_success_url(self):
        return reverse_lazy("intakes:detail", kwargs={"intake_id": self.object.pk})


class IntakeUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Intake
    form_class = IntakeForm
    template_name = "intakes/intake_form.html"
    pk_url_kwarg = "intake_id"
    title_page = "Редактирование записи о приёме"
    def get_queryset(self):
        return editable_intakes(self.request.user)
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs(); kwargs["user"] = self.request.user; return kwargs
    def get_success_url(self):
        return reverse_lazy("intakes:detail", kwargs={"intake_id": self.object.pk})


@require_POST
def intake_mark_skipped(request, intake_id):
    if not request.user.is_authenticated:
        from django.contrib.auth.views import redirect_to_login
        return redirect_to_login(request.get_full_path())
    item = get_object_or_404(editable_intakes(request.user), pk=intake_id)
    item.status = Intake.Status.SKIPPED
    item.save(update_fields=["status"])
    return redirect("intakes:detail", intake_id=item.pk)
