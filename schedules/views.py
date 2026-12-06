"""Классовые представления расписаний приёма лекарств."""
from datetime import datetime

from django.db.models import Count, Exists, F, OuterRef
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from intakes.models import Intake
from medication_site.utils import DataMixin
from .forms import ScheduleForm
from .models import Schedule


def _status(schedule, taken, now):
    if taken:
        return "Препарат уже принят."
    scheduled_minutes = schedule.total_minutes
    current_minutes = now.hour * 60 + now.minute
    if current_minutes >= scheduled_minutes:
        return "Необходимо принять препарат."
    remaining = scheduled_minutes - current_minutes
    return f"Время приема еще не наступило. Осталось примерно {remaining} мин."


class ScheduleListView(DataMixin, ListView):
    allow_empty = True  # Пустая выборка отображается штатным сообщением шаблона.
    model = Schedule
    template_name = "schedules/schedule_list.html"
    context_object_name = "schedules"
    title_page = "Расписание приёма"
    extra_context = {"page_description": "Время приёма и актуальный статус каждого расписания."}

    def get_queryset(self):
        today = timezone.localdate()
        taken_today = Intake.objects.taken().filter(
            schedule_id=OuterRef("pk"), intake_date=today
        )
        return Schedule.objects.select_related("user", "medicine", "created_by").annotate(
            taken_today=Exists(taken_today),
            intake_count=Count("intakes", distinct=True),
            computed_minutes=F("hour") * 60 + F("minute"),
        ).order_by("computed_minutes", "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = datetime.now()
        page_schedules = context.get("page_obj", context["object_list"])
        context["schedule_rows"] = [
            {"schedule": item, "status": _status(item, item.taken_today, now)}
            for item in page_schedules
        ]
        context["schedule_count"] = context["paginator"].count
        return self.get_mixin_context(context)


class ScheduleDetailView(DataMixin, DetailView):
    model = Schedule
    template_name = "schedules/schedule_detail.html"
    context_object_name = "schedule"
    pk_url_kwarg = "schedule_id"

    def get_queryset(self):
        return Schedule.objects.select_related("user", "medicine", "created_by")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        taken = self.object.intakes.taken().for_date(today).exists()
        return self.get_mixin_context(
            context,
            status_text=_status(self.object, taken, datetime.now()),
            title=f"Расписание: {self.object.medicine.name}",
        )


class ScheduleCreateView(DataMixin, CreateView):
    model = Schedule
    form_class = ScheduleForm
    template_name = "schedules/schedule_form.html"
    title_page = "Создание расписания"

    def form_valid(self, form):
        # Не подменяем пациента: он выбирается в форме отдельно.
        # Django-аккаунт фиксируется только как создатель/куратор расписания.
        if self.request.user.is_authenticated:
            form.instance.created_by = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("schedules:detail", kwargs={"schedule_id": self.object.pk})


class ScheduleUpdateView(DataMixin, UpdateView):
    model = Schedule
    form_class = ScheduleForm
    template_name = "schedules/schedule_form.html"
    pk_url_kwarg = "schedule_id"
    title_page = "Редактирование расписания"

    def get_success_url(self):
        return reverse_lazy("schedules:detail", kwargs={"schedule_id": self.object.pk})
