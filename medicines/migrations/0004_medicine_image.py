from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("medicines", "0003_medicine_slug"),
    ]

    operations = [
        migrations.AddField(
            model_name="medicine",
            name="image",
            field=models.ImageField(
                blank=True,
                help_text="Необязательное изображение лекарственного препарата.",
                null=True,
                upload_to="medicines/",
                verbose_name="Изображение",
            ),
        ),
    ]
