"""
User story: As a user, I want to change my password so that I can keep my account safe.

The test registers "jordan@fr.com", sends a PATCH request to "me" with
{"password": "new-pass-456"}, then logs in from a NEW client with the new password.

The PATCH must respond with 200, and the login with the new password must respond with 200.
"""

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase


def register(client, email="jordan@fr.com", tag="jordan", password="payback-123"):
    """Registers a user through the API. The client keeps the login cookies it gets back."""
    return client.post(
        reverse("register"),
        data={"email": email, "password": password, "tag": tag, "display_name": tag.title()},
        format="json",
    )


class Test_me_patch_password(APITestCase):
    def test_020_me_patch_password(self):
        register(self.client)
        response = self.client.patch(reverse("me"), data={"password": "new-pass-456"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 200)
        login = APIClient().post(
            reverse("login"),
            data={"email": "jordan@fr.com", "password": "new-pass-456"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
