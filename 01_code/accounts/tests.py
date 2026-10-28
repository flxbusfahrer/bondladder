from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class SignupTests(TestCase):
    def test_signup_cannot_choose_role(self):
        self.client.post(
            reverse("signup"),
            {
                "username": "eve",
                "email": "eve@example.com",
                "password1": "a-Long-pass-123",
                "password2": "a-Long-pass-123",
                "role": User.Role.ADVERTISER,
                "is_staff": "on",
            },
        )
        user = User.objects.get(username="eve")
        self.assertEqual(user.role, User.Role.CONSUMER)
        self.assertFalse(user.is_staff)
        self.assertIsNone(user.institution)
