"""
User story: As the person who asked, I want to be told when my request is declined so that I
don't wait for an answer that already came.

Jordan records a debt with Sam. Sam sends a PATCH request to the endpoint named "a_debt" with
status "declined". Jordan sends a GET request to "all_notifications".

Jordan must have exactly one notification, of kind "declined", that names Sam.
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



class Test_debt_decline_notifies_creator(APITestCase):
    def test_082_debt_decline_notifies_creator(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt = create_debt(self.client, "sam").json()
        sam.patch(reverse("a_debt", args=[debt["id"]]), data={"status": "declined"}, format="json")
        notes = self.client.get(reverse("all_notifications")).json()
        with self.subTest():
            self.assertEqual(len(notes), 1)
            self.assertEqual(notes[0]["kind"], "declined")
        self.assertIn("Sam declined", notes[0]["message"])
