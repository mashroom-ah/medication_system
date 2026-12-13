"""Формы фильтрации и регистрации фактических приёмов."""
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from medicines.models import Medicine
from schedules.models import Schedule
from .models import Intake


class IntakeFilterForm(forms.Form):
    date = forms.DateField(required=False, label="Дата приёма", widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}))
    q = forms.CharField(required=False, max_length=100, label="Поиск", widget=forms.SearchInput(attrs={"class": "form-control", "placeholder": "Лекарство или пациент"}))
    status = forms.ChoiceField(required=False, label="Статус", choices=[("", "Все статусы"), *Intake.Status.choices], widget=forms.Select(attrs={"class": "form-select"}))
    medicine = forms.ModelChoiceField(queryset=Medicine.objects.order_by("name"), required=False, label="Лекарство", empty_label="Все лекарства", widget=forms.Select(attrs={"class": "form-select"}))
    sort = forms.ChoiceField(required=False, label="Сортировка", choices=[("-date", "Сначала новые"), ("date", "Сначала старые"), ("medicine", "По лекарству")], initial="-date", widget=forms.Select(attrs={"class": "form-select"}))


class IntakeForm(forms.ModelForm):
    class Meta:
        model = Intake
        fields = ["schedule", "intake_date", "status"]
        labels = {"schedule": "Расписание", "intake_date": "Дата приёма", "status": "Результат приёма"}
        widgets = {"schedule": forms.Select(attrs={"class": "form-select"}), "intake_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}), "status": forms.Select(attrs={"class": "form-select"})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Schedule.objects.select_related("user", "medicine").order_by("user__name", "medicine__name", "hour", "minute")
        if user and not user.has_perm("schedules.view_all_schedules"):
            qs = qs.filter(created_by=user)
        self.fields["schedule"].queryset = qs

    def clean_intake_date(self):
        value = self.cleaned_data["intake_date"]
        if value > timezone.localdate():
            raise ValidationError("Нельзя зарегистрировать фактический приём на будущую дату.")
        return value

    def clean(self):
        data = super().clean()
        schedule, intake_date = data.get("schedule"), data.get("intake_date")
        if schedule and intake_date:
            duplicate = Intake.objects.filter(schedule=schedule, intake_date=intake_date)
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error("intake_date", "Для этого расписания на выбранную дату уже есть запись.")
        return data
