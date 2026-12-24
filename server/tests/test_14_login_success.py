"""
User story: As a registered user, I want to log in with my email and password so that I get the
cookies I need for every other request.

The test registers "jordan@fr.com" from a DIFFERENT client, then sends a POST request to the
endpoint named "login" with {"email": "jordan@fr.com", "password": "payback-123"}.

The endpoint must respond with a status code of 200, a body of {"user": {...}} with the email,
and set the HttpOnly "access" and "refresh" cookies.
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


class Test_login_success(APITestCase):
    def test_014_login_success(self):
        register(APIClient())
        response = self.client.post(
            reverse("login"),
            data={"email": "jordan@fr.com", "password": "payback-123"},
            format="json",
        )
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["user"]["email"], "jordan@fr.com")
        self.assertTrue(response.cookies["access"]["httponly"])
