"""
User story: As a user, I want a wrong password to be refused so that nobody can get into my
account by guessing.

The test registers "jordan@fr.com" from a different client, then sends a POST request to
"login" with the password "wrong-password".

The endpoint must respond with a status code of 401, a body that has a "detail" key, and no
"access" cookie.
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


class Test_login_fail_wrong_password(APITestCase):
    def test_015_login_fail_wrong_password(self):
        register(APIClient())
        response = self.client.post(
            reverse("login"),
            data={"email": "jordan@fr.com", "password": "wrong-password"},
            format="json",
        )
        with self.subTest():
            self.assertEqual(response.status_code, 401)
            self.assertIn("detail", response.json())
        self.assertNotIn("access", response.cookies)
