"""
User story: As a borrower, I want to accept a debt my friend recorded so that it becomes
official for both of us.

Jordan records a debt with Sam as the borrower. Sam sends a PATCH request to "a_debt" with
{"status": "confirmed"}.

The endpoint must respond with 200. The status must be "confirmed", confirmed_at must be set,
and other_person must no longer include an honesty rating (the decision is made).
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


def create_debt(client, friend_tag, i_am="lender", amount="35.00"):
    """Records a debt through the API, due in 7 days. Returns the response."""
    return client.post(
        reverse("all_debts"),
        data={
            "friend_tag": friend_tag,
            "i_am": i_am,
            "amount": amount,
            "currency": "USD",
            "reason": "Car repair",
            "due_date": str(date.today() + timedelta(days=7)),
        },
        format="json",
    )


class Test_debt_accept_by_other_person(APITestCase):
    def test_031_debt_accept_by_other_person(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt_id = create_debt(self.client, "sam").json()["id"]
        response = sam.patch(reverse("a_debt", args=[debt_id]), data={"status": "confirmed"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["status"], "confirmed")
            self.assertIsNotNone(response.json()["confirmed_at"])
        self.assertNotIn("honesty", response.json()["other_person"])
