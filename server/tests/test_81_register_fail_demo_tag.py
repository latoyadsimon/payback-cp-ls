"""
User story: As the app owner, I want "demo" tags kept for the demo account so that a real user
can't pretend to be the demo or take its friends' tags.

A visitor sends a POST request to "register" with the tag "demo_fan".

The endpoint must respond with 400 and a body that has a "tag" key.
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


class Test_register_fail_demo_tag(APITestCase):
    def test_081_register_fail_demo_tag(self):
        response = register(self.client, "fan@fr.com", "demo_fan")
        with self.subTest():
            self.assertEqual(response.status_code, 400)
        self.assertIn("tag", response.json())
