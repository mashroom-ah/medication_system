"""Формы каталога лекарств: фильтрация и управление препаратами."""
import math

from django import forms
from django.core.exceptions import ValidationError

from .models import Medicine


class MedicineFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=100,
        label="Название или единица измерения",
        widget=forms.SearchInput(attrs={
            "class": "form-control", "placeholder": "Например, витамин C",
        }),
    )
    min_dosage = forms.FloatField(
        required=False,
        min_value=0,
        label="Минимальная дозировка",
        widget=forms.NumberInput(attrs={
            "class": "form-control", "min": "0", "step": "any",
        }),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("dosage", "Сначала меньшая дозировка"),
            ("-dosage", "Сначала большая дозировка"),
            ("name", "По названию"),
            ("-name", "По названию наоборот"),
        ],
        initial="dosage",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean_min_dosage(self):
        value = self.cleaned_data.get("min_dosage")
        if value is not None and (not math.isfinite(value) or value >= 1e12):
            raise ValidationError("Укажите конечное значение дозировки меньше 1 000 000 000 000.")
        return value


class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = ["name", "dosage", "unit", "image"]
        labels = {
            "name": "Название лекарства",
            "dosage": "Дозировка",
            "unit": "Единица измерения",
            "image": "Изображение препарата",
        }
        help_texts = {
            "name": "Укажите название лекарственного препарата.",
            "dosage": "Значение должно быть больше нуля.",
            "unit": "Например: мг, мл, мкг.",
            "image": "Необязательно. Допустимые изображения до 5 МБ.",
        }
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control", "placeholder": "Название препарата",
            }),
            "dosage": forms.NumberInput(attrs={
                "class": "form-control", "min": "0.000001", "step": "any",
            }),
            "unit": forms.TextInput(attrs={
                "class": "form-control", "placeholder": "мг",
            }),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_name(self):
        value = self.cleaned_data.get("name", "").strip()
        if not value:
            raise ValidationError("Введите название лекарства.")
        return value

    def clean_dosage(self):
        value = self.cleaned_data["dosage"]
        if not math.isfinite(value) or value <= 0:
            raise ValidationError("Дозировка должна быть конечным числом больше нуля.")
        return value

    def clean_unit(self):
        value = self.cleaned_data.get("unit", "").strip()
        if not value:
            raise ValidationError("Укажите единицу измерения.")
        return value

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and image.size > 5 * 1024 * 1024:
            raise ValidationError("Размер изображения не должен превышать 5 МБ.")
        return image
