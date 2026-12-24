"""
User story: As a logged-in user, I want to log out so that nobody else using this browser can
act as me.

The test registers "jordan@fr.com", sends a POST request to the endpoint named "logout", then
sends a GET request to "me".

The logout must respond with 204 and an empty body. Afterwards, "me" must respond with 401.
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


class Test_logout_success(APITestCase):
    def test_021_logout_success(self):
        register(self.client)
        response = self.client.post(reverse("logout"))
        with self.subTest():
            self.assertEqual(response.status_code, 204)
            self.assertEqual(response.content, b"")
        self.assertEqual(self.client.get(reverse("me")).status_code, 401)
