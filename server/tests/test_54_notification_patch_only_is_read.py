"""
User story: As a user, I can mark a notification read, but I can't rewrite what it says.

Sam sends a PATCH to "a_notification" with {"is_read": true, "message": "hacked"}. The endpoint
must respond with 200, is_read must be true, and the message must be unchanged.
"""

from datetime import date, timedelta

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase


def register(client, email="jordan@fr.com", tag="jordan", password="payback-123"):
    """Registers a user through the API. The client keeps the login cookies it gets back."""
    return client.post(
        reverse("register"),
        data={"email": email, "password": password, "tag": tag, "display_name": tag.title()},
        format="json",
    )


def create_debt(client, friend_tag, i_am="lender", amount="35.00", currency="USD"):
    """Records a debt through the API, due in 7 days. Returns the response."""
    return client.post(
        reverse("all_debts"),
        data={
            "friend_tag": friend_tag,
            "i_am": i_am,
            "amount": amount,
            "currency": currency,
            "reason": "Car repair",
            "due_date": str(date.today() + timedelta(days=7)),
        },
        format="json",
    )


class Test_notification_patch_only_is_read(APITestCase):
    def test_054_notification_patch_only_is_read(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        create_debt(self.client, "sam")
        note = sam.get(reverse("all_notifications")).json()[0]
        response = sam.patch(
            reverse("a_notification", args=[note["id"]]), data={"is_read": True, "message": "hacked"}, format="json"
        )
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.json()["is_read"])
        self.assertEqual(response.json()["message"], note["message"])
