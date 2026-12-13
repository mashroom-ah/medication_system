from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [("schedules", "0004_schedule_created_by")]
    operations = [migrations.AlterModelOptions(
        name="schedule",
        options={"ordering": ["hour", "minute", "id"], "verbose_name": "Расписание", "verbose_name_plural": "Расписания", "permissions": [
            ("view_all_schedules", "Может просматривать расписания всех аккаунтов"),
            ("change_all_schedules", "Может изменять расписания всех аккаунтов"),
        ]},
    )]
