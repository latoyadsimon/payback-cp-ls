"""
User story: As a borrower, I don't want the lender to confirm a debt for me so that nobody can
agree on my behalf.

Jordan records a debt with Sam, then JORDAN sends a PATCH request to "a_debt" with
{"status": "confirmed"}.

The endpoint must respond with 403, and the debt must still be "pending".
"""

from datetime import date, timedelta

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from debt_app.models import Debt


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


class Test_debt_accept_fail_by_creator(APITestCase):
    def test_032_debt_accept_fail_by_creator(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        debt_id = create_debt(self.client, "sam").json()["id"]
        response = self.client.patch(reverse("a_debt", args=[debt_id]), data={"status": "confirmed"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 403)
        self.assertEqual(Debt.objects.get(pk=debt_id).status, "pending")
