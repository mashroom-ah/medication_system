
"""Авторизованные представления личных расписаний."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Exists, F, OuterRef
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from intakes.models import Intake
from medication_site.utils import DataMixin

from .forms import ScheduleFilterForm, ScheduleForm
from .models import Schedule


def _status(schedule, taken, now):
    if taken:
        return "Препарат уже принят."

    scheduled = schedule.total_minutes
    current = now.hour * 60 + now.minute

    if current >= scheduled:
        return "Необходимо принять препарат."

    return (
        f"Время приема еще не наступило. "
        f"Осталось примерно {scheduled - current} мин."
    )


class ScheduleAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = Schedule.objects.select_related(
            "user", "medicine", "created_by"
        )

        if self.request.user.has_perm("schedules.view_all_schedules"):
            return qs

        return qs.filter(created_by=self.request.user)


class ScheduleListView(ScheduleAccessMixin, DataMixin, ListView):
    allow_empty = True
    model = Schedule
    template_name = "schedules/schedule_list.html"
    context_object_name = "schedules"
    title_page = "Расписание приёма"

    extra_context = {
        "page_description": "Ваши расписания и статус приёма лекарств."
    }

    def get_queryset(self):
        today = timezone.localdate()

        taken = Intake.objects.taken().filter(
            schedule_id=OuterRef("pk"),
            intake_date=today,
        )

        # Передаём текущего пользователя в форму фильтрации.
        # Благодаря этому пользователь не увидит лекарства,
        # связанные только с чужими расписаниями.
        self.filter_form = ScheduleFilterForm(
            self.request.GET or None,
            user=self.request.user,
        )

        self.filter_valid = (
            self.filter_form.is_bound
            and self.filter_form.is_valid()
        )

        qs = super().get_queryset().annotate(
            taken_today=Exists(taken),
            intake_count=Count("intakes", distinct=True),
            computed_minutes=F("hour") * 60 + F("minute"),
        )

        self.query = ""
        self.period = ""
        self.medicine_id = ""
        self.sort = "time"

        if self.filter_valid:
            data = self.filter_form.cleaned_data

            self.query = data.get("q", "")
            medicine = data.get("medicine")
            self.medicine_id = medicine.pk if medicine else ""
            self.period = data.get("period", "")
            self.sort = data.get("sort") or "time"

            if self.query:
                qs = qs.filter(
                    user__name__icontains=self.query
                )

            if medicine:
                qs = qs.filter(medicine=medicine)

            if self.period == "night":
                qs = qs.filter(is_night=True)

            elif self.period == "day":
                qs = qs.filter(is_night=False)

        ordering = {
            "time": "computed_minutes",
            "medicine": "medicine__name",
            "patient": "user__name",
        }

        return qs.order_by(
            ordering.get(self.sort, "computed_minutes"),
            "id",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        now = timezone.localtime()
        items = context.get(
            "page_obj",
            context["object_list"],
        )

        context["schedule_rows"] = [
            {
                "schedule": obj,
                "status": _status(
                    obj,
                    obj.taken_today,
                    now,
                ),
            }
            for obj in items
        ]

        context["schedule_count"] = context["paginator"].count

        context.update({
            "form": self.filter_form,
            "query": self.query,
            "period": self.period,
            "medicine_id": self.medicine_id,
            "sort": self.sort,
            "filter_error": (
                self.filter_form.is_bound
                and not self.filter_valid
            ),
        })

        return self.get_mixin_context(context)


class ScheduleDetailView(
    ScheduleAccessMixin,
    DataMixin,
    DetailView,
):
    model = Schedule
    template_name = "schedules/schedule_detail.html"
    context_object_name = "schedule"
    pk_url_kwarg = "schedule_id"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        today = timezone.localdate()

        taken = (
            self.object.intakes
            .taken()
            .for_date(today)
            .exists()
        )

        return self.get_mixin_context(
            context,
            status_text=_status(
                self.object,
                taken,
                timezone.localtime(),
            ),
            title=f"Расписание: {self.object.medicine.name}",
        )


class ScheduleCreateView(
    LoginRequiredMixin,
    DataMixin,
    CreateView,
):
    model = Schedule
    form_class = ScheduleForm
    template_name = "schedules/schedule_form.html"
    title_page = "Создание расписания"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            "schedules:detail",
            kwargs={"schedule_id": self.object.pk},
        )


class ScheduleUpdateView(
    ScheduleAccessMixin,
    DataMixin,
    UpdateView,
):
    model = Schedule
    form_class = ScheduleForm
    template_name = "schedules/schedule_form.html"
    pk_url_kwarg = "schedule_id"
    title_page = "Редактирование расписания"

    def get_queryset(self):
        qs = super().get_queryset()

        if self.request.user.has_perm(
            "schedules.change_all_schedules"
        ):
            return qs

        return qs.filter(created_by=self.request.user)

    def get_success_url(self):
        return reverse_lazy(
            "schedules:detail",
            kwargs={"schedule_id": self.object.pk},
        )
