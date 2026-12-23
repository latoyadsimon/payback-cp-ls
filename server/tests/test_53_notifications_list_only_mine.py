"""
User story: As a user, I only want to see my own notifications, and I want to filter to the
unread ones.

Jordan records debts with Sam and with Riley. Sam marks his notification read. Sam's GET to
"all_notifications" must return 1 item, and the same request with ?unread=true must return 0.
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


class Test_notifications_list_only_mine(APITestCase):
    def test_053_notifications_list_only_mine(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        register(APIClient(), "riley@fr.com", "riley")
        create_debt(self.client, "sam")
        create_debt(self.client, "riley")
        note_id = sam.get(reverse("all_notifications")).json()[0]["id"]
        sam.patch(reverse("a_notification", args=[note_id]), data={"is_read": True}, format="json")
        with self.subTest():
            self.assertEqual(len(sam.get(reverse("all_notifications")).json()), 1)
        self.assertEqual(sam.get(reverse("all_notifications"), {"unread": "true"}).json(), [])
