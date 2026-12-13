from django.test import TestCase
from django.urls import reverse
from .models import User

class UserFlowTests(TestCase):
    def test_registration_creates_user_and_logs_in(self):
        response = self.client.post(reverse("users:register"), {
            "username": "testuser", "first_name": "Тест", "last_name": "Пользователь",
            "email": "test@example.com", "password1": "StrongPass123!", "password2": "StrongPass123!",
        })
        self.assertRedirects(response, reverse("users:registered"))
        self.assertTrue(User.objects.filter(username="testuser").exists())
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_profile_requires_authentication_and_username_is_not_editable(self):
        response = self.client.get(reverse("users:profile"))
        self.assertEqual(response.status_code, 302)
        user = User.objects.create_user(username="owner", email="owner@example.com", first_name="Имя", password="StrongPass123!")
        self.client.force_login(user)
        response = self.client.get(reverse("users:profile_edit"))
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("username", response.context["form"].fields)
