
"""Формы создания/редактирования и фильтрации расписаний."""

from django import forms
from django.core.exceptions import ValidationError

from medicines.models import Medicine
from .models import Schedule


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = Schedule
        fields = ["user", "medicine", "hour", "minute"]
        labels = {
            "user": "Пользователь",
            "medicine": "Лекарство",
            "hour": "Час приёма",
            "minute": "Минута приёма",
        }
        help_texts = {
            "user": "Для кого составляется расписание.",
            "medicine": "Выберите препарат из каталога.",
            "hour": "Целое число от 0 до 23.",
            "minute": "Целое число от 0 до 59.",
        }
        widgets = {
            "user": forms.Select(attrs={"class": "form-select"}),
            "medicine": forms.Select(attrs={"class": "form-select"}),
            "hour": forms.NumberInput(
                attrs={"class": "form-control", "min": 0, "max": 23}
            ),
            "minute": forms.NumberInput(
                attrs={"class": "form-control", "min": 0, "max": 59}
            ),
        }

    def clean_hour(self):
        value = self.cleaned_data["hour"]
        if not 0 <= value <= 23:
            raise ValidationError(
                "Час должен находиться в диапазоне от 0 до 23."
            )
        return value

    def clean_minute(self):
        value = self.cleaned_data["minute"]
        if not 0 <= value <= 59:
            raise ValidationError(
                "Минута должна находиться в диапазоне от 0 до 59."
            )
        return value


class ScheduleFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=100,
        label="Поиск по пациенту",
        widget=forms.SearchInput(
            attrs={
                "class": "form-control",
                "placeholder": "Имя пациента",
            }
        ),
    )

    medicine = forms.ModelChoiceField(
        queryset=Medicine.objects.none(),
        required=False,
        label="Лекарство",
        empty_label="Все лекарства",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    period = forms.ChoiceField(
        required=False,
        label="Время суток",
        choices=[
            ("", "Любое время"),
            ("day", "День"),
            ("night", "Ночь"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("time", "По времени"),
            ("medicine", "По лекарству"),
            ("patient", "По пациенту"),
        ],
        initial="time",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            if user.has_perm("schedules.view_all_schedules"):
                self.fields["medicine"].queryset = (
                    Medicine.objects.filter(
                        schedules__isnull=False
                    ).distinct().order_by("name")
                )
            else:
                self.fields["medicine"].queryset = (
                    Medicine.objects.filter(
                        schedules__created_by=user
                    ).distinct().order_by("name")
                )
