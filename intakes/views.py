"""История фактических приёмов: фильтрация, создание и изменение записей."""
import re

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import IntakeFilterForm, IntakeForm
from .models import Intake


def intakes(request):
    form = IntakeFilterForm(request.GET or None)
    form_valid = form.is_bound and form.is_valid()
    queryset = Intake.objects.select_related("schedule__user", "schedule__medicine")
    query = status = user_id = medicine_id = ""
    date_raw = ""
    sort = "-date"
    if form_valid:
        intake_date = form.cleaned_data.get("date")
        query = form.cleaned_data.get("q", "")
        status = form.cleaned_data.get("status", "")
        user = form.cleaned_data.get("user")
        medicine = form.cleaned_data.get("medicine")
        user_id = user.pk if user else ""
        medicine_id = medicine.pk if medicine else ""
        sort = form.cleaned_data.get("sort") or "-date"
        date_raw = intake_date.isoformat() if intake_date else ""
        if intake_date:
            queryset = queryset.for_date(intake_date)
        if user:
            queryset = queryset.filter(schedule__user=user)
        if medicine:
            queryset = queryset.filter(schedule__medicine=medicine)
        if query:
            escaped_query = re.escape(query)
            queryset = queryset.filter(
                Q(schedule__medicine__name__iregex=escaped_query)
                | Q(schedule__user__name__iregex=escaped_query)
            )
        if status:
            queryset = queryset.filter(status=status)
    sort_options = {
        "-date": "-intake_date", "date": "intake_date",
        "user": "schedule__user__name", "medicine": "schedule__medicine__name",
    }
    queryset = queryset.order_by(sort_options.get(sort, "-intake_date"), "-id")
    page_obj = Paginator(queryset, 10).get_page(request.GET.get("page", 1))
    return render(request, "intakes/intake_list.html", {
        "intakes": page_obj.object_list,
        "page_obj": page_obj,
        "form": form,
        "intake_date": date_raw,
        "query": query,
        "status": status,
        "user_id": user_id,
        "medicine_id": medicine_id,
        "sort": sort,
        "filter_error": form.is_bound and not form_valid,
    })


def intake_detail(request, intake_id):
    item = get_object_or_404(
        Intake.objects.select_related("schedule__user", "schedule__medicine"),
        pk=intake_id,
    )
    return render(request, "intakes/intake_detail.html", {"intake": item})


def intake_create(request):
    if request.method == "POST":
        form = IntakeForm(request.POST)
        if form.is_valid():
            item = form.save()
            return redirect("intakes:detail", intake_id=item.pk)
    else:
        form = IntakeForm(initial={"intake_date": timezone.localdate()})
    return render(request, "intakes/intake_form.html", {"form": form})


def intake_update(request, intake_id):
    item = get_object_or_404(Intake, pk=intake_id)
    if request.method == "POST":
        form = IntakeForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("intakes:detail", intake_id=item.pk)
    else:
        form = IntakeForm(instance=item)
    return render(request, "intakes/intake_form.html", {
        "form": form, "intake": item,
    })


@require_POST
def intake_mark_skipped(request, intake_id):
    """Помечает запись как пропущенную, не удаляя историю приёма."""
    item = get_object_or_404(Intake, pk=intake_id)
    item.status = Intake.Status.SKIPPED
    item.save(update_fields=["status"])
    return redirect("intakes:detail", intake_id=item.pk)
