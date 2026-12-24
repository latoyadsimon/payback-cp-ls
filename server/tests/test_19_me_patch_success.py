"""
User story: As a user, I want to update my display name and home currency so that the app shows
my name and money the way I want.

The test registers "jordan@fr.com", then sends a PATCH request to "me" with
{"display_name": "Jordan B.", "home_currency": "eur"}.

The endpoint must respond with a status code of 200. The display_name must now be "Jordan B."
and the home_currency must be saved in capitals as "EUR".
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


class Test_me_patch_success(APITestCase):
    def test_019_me_patch_success(self):
        register(self.client)
        response = self.client.patch(
            reverse("me"),
            data={"display_name": "Jordan B.", "home_currency": "eur"},
            format="json",
        )
        with self.subTest():
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["display_name"], "Jordan B.")
        self.assertEqual(response.json()["home_currency"], "EUR")
