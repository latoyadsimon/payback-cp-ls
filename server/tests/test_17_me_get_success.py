"""
User story: As a logged-in user, I want to see my own account details so that the Settings page
can show them.

The test registers "jordan@fr.com" (the client keeps the cookies), then sends a GET request to
the endpoint named "me".

The endpoint must respond with a status code of 200 and a body with the email, tag,
display_name, home_currency and reminders_enabled, but NOT the password.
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


class Test_me_get_success(APITestCase):
    def test_017_me_get_success(self):
        register(self.client)
        response = self.client.get(reverse("me"))
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertNotIn("password", response.json())
        self.assertEqual(response.json()["email"], "jordan@fr.com")
        self.assertEqual(response.json()["home_currency"], "USD")
