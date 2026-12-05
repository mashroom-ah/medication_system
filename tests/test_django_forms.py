"""Проверки сценариев Django Forms из практической работы № 11."""
from datetime import date

from django.test import TestCase
from django.urls import reverse

from homepage.models import User
from intakes.models import Intake
from medicines.models import Medicine
from schedules.models import Schedule


class MedicationFormsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create(name="Анна", age=28)
        cls.medicine = Medicine.objects.create(name="Витамин C", dosage=500, unit="мг")
        cls.schedule = Schedule.objects.create(
            user=cls.user, medicine=cls.medicine, hour=9, minute=30
        )
        cls.intake = Intake.objects.create(
            schedule=cls.schedule, intake_date=date(2026, 12, 1),
            status=Intake.Status.TAKEN,
        )

    def test_medicine_filter_form_accepts_valid_get_values(self):
        response = self.client.get(reverse("medicines:list"), {
            "q": "витамин", "min_dosage": "100", "sort": "-dosage",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.count, 1)

    def test_medicine_filter_form_reports_invalid_dosage(self):
        response = self.client.get(reverse("medicines:list"), {"min_dosage": "abc"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["filter_error"])

    def test_create_and_update_medicine_with_modelform(self):
        create = self.client.post(reverse("medicines:create"), {
            "name": "Магний", "dosage": "250", "unit": "мг",
        })
        self.assertEqual(create.status_code, 302)
        medicine = Medicine.objects.get(name="Магний")
        update = self.client.post(reverse("medicines:update", args=[medicine.slug]), {
            "name": "Магний B6", "dosage": "300", "unit": "мг",
        })
        self.assertEqual(update.status_code, 302)
        medicine.refresh_from_db()
        self.assertEqual(medicine.dosage, 300)

    def test_invalid_medicine_is_not_saved(self):
        response = self.client.post(reverse("medicines:create"), {
            "name": "", "dosage": "0", "unit": "мг",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Medicine.objects.filter(name="").exists())

    def test_create_and_update_schedule(self):
        response = self.client.post(reverse("schedules:create"), {
            "user": self.user.pk, "medicine": self.medicine.pk,
            "hour": 12, "minute": 15,
        })
        self.assertEqual(response.status_code, 302)
        schedule = Schedule.objects.get(hour=12, minute=15)
        response = self.client.post(reverse("schedules:update", args=[schedule.pk]), {
            "user": self.user.pk, "medicine": self.medicine.pk,
            "hour": 13, "minute": 0,
        })
        self.assertEqual(response.status_code, 302)
        schedule.refresh_from_db()
        self.assertEqual((schedule.hour, schedule.minute), (13, 0))

    def test_intake_filter_uses_model_choice_and_status(self):
        response = self.client.get(reverse("intakes:list"), {
            "user": self.user.pk, "medicine": self.medicine.pk,
            "status": Intake.Status.TAKEN,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.count, 1)

    def test_create_intake_and_prevent_duplicate_for_schedule_date(self):
        response = self.client.post(reverse("intakes:create"), {
            "schedule": self.schedule.pk, "intake_date": "2026-12-02",
            "status": Intake.Status.MISSED,
        })
        self.assertEqual(response.status_code, 302)
        response = self.client.post(reverse("intakes:create"), {
            "schedule": self.schedule.pk, "intake_date": "2026-12-01",
            "status": Intake.Status.TAKEN,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Intake.objects.filter(
            schedule=self.schedule, intake_date=date(2026, 12, 1)
        ).count(), 1)

    def test_skip_action_requires_post_and_preserves_record(self):
        url = reverse("intakes:skip", args=[self.intake.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.intake.refresh_from_db()
        self.assertEqual(self.intake.status, Intake.Status.SKIPPED)
        self.assertTrue(Intake.objects.filter(pk=self.intake.pk).exists())
