"""
User story: As a user, I want one button that marks everything read.

Jordan and Riley each record a debt with Sam. Sam sends a POST to "read_all_notifications".
The endpoint must respond with 200 and {"updated": 2}, and ?unread=true must then return 0 items.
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


class Test_notifications_read_all(APITestCase):
    def test_056_notifications_read_all(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        riley = APIClient()
        register(riley, "riley@fr.com", "riley")
        create_debt(self.client, "sam")
        create_debt(riley, "sam")
        response = sam.post(reverse("read_all_notifications"))
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"updated": 2})
        self.assertEqual(sam.get(reverse("all_notifications"), {"unread": "true"}).json(), [])
