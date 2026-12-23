"""
User story: As a user, nobody else can delete my notifications.

Jordan records a debt with Sam, which gives Sam a notification. Jordan sends a DELETE to
"a_notification" for Sam's notification. The endpoint must respond with 404, and Sam's DELETE of
the same notification must respond with 204.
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


class Test_notification_delete_fail_not_mine(APITestCase):
    def test_055_notification_delete_fail_not_mine(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        create_debt(self.client, "sam")
        note_id = sam.get(reverse("all_notifications")).json()[0]["id"]
        with self.subTest():
            self.assertEqual(self.client.delete(reverse("a_notification", args=[note_id])).status_code, 404)
        self.assertEqual(sam.delete(reverse("a_notification", args=[note_id])).status_code, 204)
