from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class RegisterApiTests(APITestCase):
    def test_register_creates_user_and_returns_tokens(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "sophea",
                "email": "sophea@example.com",
                "password": "StrongPass123!",
                "confirm_password": "StrongPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["email"], "sophea@example.com")
        self.assertTrue(User.objects.filter(email="sophea@example.com").exists())

    def test_register_requires_matching_password_confirmation(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "dara",
                "email": "dara@example.com",
                "password": "StrongPass123!",
                "confirm_password": "DifferentPass123!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("confirm_password", response.data)
        self.assertFalse(User.objects.filter(email="dara@example.com").exists())
