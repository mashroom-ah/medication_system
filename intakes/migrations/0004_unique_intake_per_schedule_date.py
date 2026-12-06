from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("intakes", "0003_intake_status_choices"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="intake",
            constraint=models.UniqueConstraint(
                fields=("schedule", "intake_date"),
                name="unique_intake_per_schedule_date",
            ),
        ),
    ]
