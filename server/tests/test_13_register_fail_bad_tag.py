"""
User story: As a user, I want every @tag to follow one simple format so that friends can type
it and find me.

The test sends a POST request to "register" with the tag "Jordan!", which has a capital letter
and a symbol.

The endpoint must respond with a status code of 400 and a body that has a "tag" key.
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


class Test_register_fail_bad_tag(APITestCase):
    def test_013_register_fail_bad_tag(self):
        response = register(self.client, tag="Jordan!")
        with self.subTest():
            self.assertEqual(response.status_code, 400)
        self.assertIn("tag", response.json())
