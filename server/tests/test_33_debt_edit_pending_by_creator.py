"""
User story: As the person who recorded a debt, I want to fix a mistake while it's still pending
so that my friend sees the right amount.

Jordan records a $35.00 debt with Sam, then sends a PATCH request to "a_debt" with
{"amount": "40.00"}.

The endpoint must respond with 200 and the amount must now be "40.00".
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


class Test_debt_edit_pending_by_creator(APITestCase):
    def test_033_debt_edit_pending_by_creator(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        debt_id = create_debt(self.client, "sam").json()["id"]
        response = self.client.patch(reverse("a_debt", args=[debt_id]), data={"amount": "40.00"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["amount"], "40.00")
