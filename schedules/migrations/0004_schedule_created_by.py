from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("schedules", "0003_schedule_total_minutes"),
    ]

    operations = [
        migrations.AddField(
            model_name="schedule",
            name="created_by",
            field=models.ForeignKey(
                blank=True,
                help_text="Аккаунт человека, который ведёт учёт для пациента.",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="created_medication_schedules",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Создатель расписания",
            ),
        ),
    ]
