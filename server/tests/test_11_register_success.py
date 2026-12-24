"""
User story: As a visitor, I want to sign up with my email, a password, an @tag and a display
name so that I have a Payback account and I'm logged in right away.

The test sends a POST request to the endpoint named "register" with the body
{"email": "jordan@fr.com", "password": "payback-123", "tag": "jordan", "display_name": "Jordan"}.

The endpoint must respond with a status code of 201 and a body of {"user": {...}} that has the
new user's email and tag but NEVER the password. The response must set two HttpOnly cookies,
"access" and "refresh", which hold the JWTs.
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


class Test_register_success(APITestCase):
    def test_011_register_success(self):
        response = register(self.client)
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()["user"]["email"], "jordan@fr.com")
            self.assertEqual(response.json()["user"]["tag"], "jordan")
            self.assertNotIn("password", response.json()["user"])
        self.assertTrue(response.cookies["access"]["httponly"])
        self.assertTrue(response.cookies["refresh"]["httponly"])
