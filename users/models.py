from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField("Электронная почта", unique=True)
    first_name = models.CharField("Имя", max_length=150)
    last_name = models.CharField("Фамилия", max_length=150, blank=True)

    REQUIRED_FIELDS = ["email", "first_name"]

    class Meta:
        verbose_name = "Учётная запись"
        verbose_name_plural = "Учётные записи"
        ordering = ["username"]

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def display_name(self):
        return self.get_full_name() or self.username
