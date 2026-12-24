"""
User story: As a logged-in user, I want my session to renew quietly when my 15-minute access
token runs out so that I'm not kicked out while using the app.

The test registers "jordan@fr.com", remembers the "refresh" cookie, then sends a POST request to
the endpoint named "refresh".

The endpoint must respond with 204 and set a NEW "refresh" cookie (rotation). Sending the OLD
refresh token again must then respond with 401, because it was blacklisted.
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


class Test_refresh_success(APITestCase):
    def test_022_refresh_success(self):
        register(self.client)
        old_refresh = self.client.cookies["refresh"].value
        response = self.client.post(reverse("refresh"))
        with self.subTest():
            self.assertEqual(response.status_code, 204)
            self.assertNotEqual(response.cookies["refresh"].value, old_refresh)
        self.client.cookies["refresh"] = old_refresh
        self.assertEqual(self.client.post(reverse("refresh")).status_code, 401)
