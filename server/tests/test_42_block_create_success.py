"""
User story: As a user, I want to block someone so that they can't send me debt requests or find
me in search.

The test registers "jordan" and "sam". Jordan sends a POST request to the endpoint named
"all_blocks" with {"blocked_tag": "sam", "level": "block", "reason": "Spam"}.

The endpoint must respond with 201, with blocked_tag "sam" and level "block".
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


class Test_block_create_success(APITestCase):
    def test_042_block_create_success(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        response = self.client.post(
            reverse("all_blocks"), data={"blocked_tag": "sam", "level": "block", "reason": "Spam"}, format="json"
        )
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()["blocked_tag"], "sam")
        self.assertEqual(response.json()["level"], "block")
