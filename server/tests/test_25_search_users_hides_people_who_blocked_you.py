"""
User story: As a user who blocked someone, I want to disappear from their search so that they
stop finding me. A pause should NOT hide me.

The test registers "jordan" and "sam". Sam BLOCKS Jordan, then Jordan searches ?tag=sa. Sam
then changes the block to a PAUSE, and Jordan searches again.

The first search must return an empty list. The second search must return Sam.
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


class Test_search_users_hides_people_who_blocked_you(APITestCase):
    def test_025_search_users_hides_people_who_blocked_you(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        block_id = sam.post(
            reverse("all_blocks"), data={"blocked_tag": "jordan", "level": "block"}, format="json"
        ).json()["id"]
        with self.subTest():
            self.assertEqual(self.client.get(reverse("search_users"), {"tag": "sa"}).json(), [])
        sam.patch(reverse("a_block", args=[block_id]), data={"level": "pause"}, format="json")
        self.assertEqual(len(self.client.get(reverse("search_users"), {"tag": "sa"}).json()), 1)
