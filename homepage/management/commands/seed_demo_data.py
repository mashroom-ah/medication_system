
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from homepage.models import User
from medicines.models import Medicine
from schedules.models import Schedule
from intakes.models import Intake


class Command(BaseCommand):
    help = "Добавление дополнительных данных для демонстрации"

    def handle(self, *args, **options):

        # 1. Пользователи
        users_data = [
            ("Анна Смирнова", 24),
            ("Михаил Иванов", 35),
            ("Елена Петрова", 42),
            ("Иван Соколов", 61),
        ]

        users = {}

        for name, age in users_data:
            user, _ = User.objects.get_or_create(
                name=name,
                defaults={"age": age}
            )
            users[name] = user

        # 2. Лекарства
        medicines_data = [
            ("Парацетамол", 500, "мг"),
            ("Ибупрофен", 200, "мг"),
            ("Витамин D3", 1000, "МЕ"),
            ("Магний", 400, "мг"),
            ("Омепразол", 20, "мг"),
            ("Цетиризин", 10, "мг"),
        ]

        medicines = {}

        for name, dosage, unit in medicines_data:
            medicine, _ = Medicine.objects.get_or_create(
                name=name,
                dosage=dosage,
                unit=unit
            )
            medicines[name] = medicine

        # 3. Расписания
        schedules_data = [
            ("Анна Смирнова", "Витамин D3", 8, 0),
            ("Анна Смирнова", "Магний", 21, 0),
            ("Анна Смирнова", "Цетиризин", 22, 30),

            ("Михаил Иванов", "Омепразол", 7, 30),
            ("Михаил Иванов", "Парацетамол", 13, 0),
            ("Михаил Иванов", "Ибупрофен", 19, 15),

            ("Елена Петрова", "Витамин D3", 9, 0),
            ("Елена Петрова", "Магний", 20, 30),
            ("Елена Петрова", "Омепразол", 8, 15),

            ("Иван Соколов", "Парацетамол", 10, 0),
            ("Иван Соколов", "Ибупрофен", 16, 45),
            ("Иван Соколов", "Цетиризин", 23, 0),
        ]

        schedules = []

        for user_name, medicine_name, hour, minute in schedules_data:
            schedule, _ = Schedule.objects.get_or_create(
                user=users[user_name],
                medicine=medicines[medicine_name],
                hour=hour,
                minute=minute
            )
            schedules.append(schedule)

        # 4. История приёмов
        statuses = [
            Intake.Status.TAKEN,
            Intake.Status.MISSED,
            Intake.Status.SKIPPED,
        ]

        today = date.today()
        created_count = 0

        for index, schedule in enumerate(schedules):
            for day_offset in range(3):

                intake_date = today - timedelta(days=day_offset)

                status = statuses[
                    (index + day_offset) % len(statuses)
                ]

                _, created = Intake.objects.get_or_create(
                    schedule=schedule,
                    intake_date=intake_date,
                    defaults={"status": status}
                )

                if created:
                    created_count += 1

        # 5. Результат
        self.stdout.write(
            self.style.SUCCESS(
                "Данные успешно добавлены!"
            )
        )

        self.stdout.write(
            f"Пользователей: {len(users_data)}"
        )

        self.stdout.write(
            f"Лекарств: {len(medicines_data)}"
        )

        self.stdout.write(
            f"Расписаний: {len(schedules)}"
        )

        self.stdout.write(
            f"Новых записей истории: {created_count}"
        )
