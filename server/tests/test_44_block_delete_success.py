"""
User story: As a user, I want to unblock someone when we're good again.

Jordan blocks Sam, then sends a DELETE request to "a_block".

The endpoint must respond with 204, and a GET request to "all_blocks" must return an empty list.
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


class Test_block_delete_success(APITestCase):
    def test_044_block_delete_success(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        block_id = self.client.post(
            reverse("all_blocks"), data={"blocked_tag": "sam", "level": "block"}, format="json"
        ).json()["id"]
        response = self.client.delete(reverse("a_block", args=[block_id]))
        with self.subTest():
            self.assertEqual(response.status_code, 204)
        self.assertEqual(self.client.get(reverse("all_blocks")).json(), [])
