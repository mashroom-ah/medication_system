from django.conf import settings
from django.db import models
from django.db.models import Case, F, Q, Value, When


class Schedule(models.Model):
    """Расписание приёма конкретного лекарства пользователем."""

    user = models.ForeignKey(
        "homepage.User",
        on_delete=models.PROTECT,
        related_name="schedules",
        verbose_name="Пользователь",
        help_text="Пользователь, для которого создано расписание.",
    )
    # Пациент (user) и владелец аккаунта (created_by) — разные роли.
    # Поле nullable для совместимости с существующими и анонимными сценариями.
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_medication_schedules",
        verbose_name="Создатель расписания",
        help_text="Аккаунт человека, который ведёт учёт для пациента.",
    )
    medicine = models.ForeignKey(
        "medicines.Medicine",
        on_delete=models.PROTECT,
        related_name="schedules",
        verbose_name="Лекарство",
        help_text="Лекарство, которое нужно принимать.",
    )
    hour = models.PositiveSmallIntegerField(
        verbose_name="Час",
        help_text="Час приёма от 0 до 23.",
    )
    minute = models.PositiveSmallIntegerField(
        verbose_name="Минута",
        help_text="Минута приёма от 0 до 59.",
    )
    is_night = models.GeneratedField(
        expression=Case(
            When(Q(hour__gte=22) | Q(hour__lt=6), then=Value(True)),
            default=Value(False),
            output_field=models.BooleanField(),
        ),
        output_field=models.BooleanField(),
        db_persist=True,
        verbose_name="Ночное расписание",
        help_text="Вычисляется БД: с 22:00 до 05:59.",
    )
    total_minutes = models.GeneratedField(
        expression=F("hour") * 60 + F("minute"),
        output_field=models.PositiveSmallIntegerField(),
        db_persist=True,
        verbose_name="Минут от начала суток",
        help_text="Вычисляется базой данных из часа и минуты.",
    )

    class Meta:
        ordering = ["hour", "minute", "id"]
        verbose_name = "Расписание"
        verbose_name_plural = "Расписания"
        permissions = [
            ("view_all_schedules", "Может просматривать расписания всех аккаунтов"),
            ("change_all_schedules", "Может изменять расписания всех аккаунтов"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(hour__gte=0) & Q(hour__lte=23),
                name="schedule_hour_0_23",
            ),
            models.CheckConstraint(
                condition=Q(minute__gte=0) & Q(minute__lte=59),
                name="schedule_minute_0_59",
            ),
        ]

    def __str__(self):
        return (
            f"{self.medicine.name} для {self.user.name}, "
            f"{self.hour:02d}:{self.minute:02d}"
        )
