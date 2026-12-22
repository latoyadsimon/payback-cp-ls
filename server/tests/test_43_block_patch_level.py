"""
User story: As a user who paused someone, I want to change it to a block (or back) without
starting over.

Jordan PAUSES Sam, then sends a PATCH request to "a_block" with {"level": "block"}.

The endpoint must respond with 200 and the level must now be "block".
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


class Test_block_patch_level(APITestCase):
    def test_043_block_patch_level(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        block_id = self.client.post(
            reverse("all_blocks"), data={"blocked_tag": "sam", "level": "pause"}, format="json"
        ).json()["id"]
        response = self.client.patch(reverse("a_block", args=[block_id]), data={"level": "block"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["level"], "block")
