"""
User story: As a user, I want my email to belong only to me so that nobody else can create an
account with it.

The test registers "jordan@fr.com", then sends another POST request to "register" with the same
email and a different tag.

The endpoint must respond with a status code of 400 and a body that has an "email" key.
"""

from django.urls import reverse
from rest_framework.test import APITestCase


def register(client, email="jordan@fr.com", tag="jordan", password="payback-123"):
    """Registers a user through the API. The client keeps the login cookies it gets back."""
    return client.post(
        reverse("register"),
        data={"email": email, "password": password, "tag": tag, "display_name": tag.title()},
        format="json",
    )


class Test_register_fail_duplicate_email(APITestCase):
    def test_012_register_fail_duplicate_email(self):
        register(self.client)
        response = register(self.client, tag="jordan2")
        with self.subTest():
            self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.json())
