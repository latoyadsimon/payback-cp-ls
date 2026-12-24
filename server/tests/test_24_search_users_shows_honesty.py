"""
User story: As a lender, I want to look someone up by @tag and see their honesty rating so that
I can decide whether to lend to them.

The test registers "jordan" (this client) and "sam" (another client), then Jordan sends a GET
request to the endpoint named "search_users" with ?tag=sa.

The endpoint must respond with 200 and a list with exactly one person: tag "sam", with an
"honesty" object whose label is "New" (Sam has no history yet). The result must NOT include
Sam's email.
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


class Test_search_users_shows_honesty(APITestCase):
    def test_024_search_users_shows_honesty(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        response = self.client.get(reverse("search_users"), {"tag": "sa"})
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.json()), 1)
            self.assertNotIn("email", response.json()[0])
        self.assertEqual(response.json()[0]["tag"], "sam")
        self.assertEqual(response.json()[0]["honesty"]["label"], "New")
