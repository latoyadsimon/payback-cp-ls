"""
User story: As a borrower, I want to be told when someone records a debt with me so that I can
confirm or dispute it quickly.

Jordan records a debt where Sam is the borrower. Sam sends a GET request to the endpoint named
"all_notifications".

The list must hold exactly one notification, of kind "request", that is unread.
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


class Test_debt_create_notifies_other_person(APITestCase):
    def test_052_debt_create_notifies_other_person(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        create_debt(self.client, "sam")
        notes = sam.get(reverse("all_notifications")).json()
        with self.subTest():
            self.assertEqual(len(notes), 1)
            self.assertEqual(notes[0]["kind"], "request")
        self.assertFalse(notes[0]["is_read"])
