"""
User story: As a lender, I want to record cash my friend handed me, and as a borrower I want to
confirm it first, so that nobody's balance changes on one person's word.

Jordan lends Sam $35.00 and Sam confirms it. JORDAN sends a POST request to "debt_repayments"
with {"amount": "15.00"}.

The endpoint must respond with 201 and status "pending", and the debt's remaining balance must
still be "35.00" until Sam confirms it.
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


def confirmed_debt(lender_client, borrower_client, borrower_tag, amount="35.00"):
    """The lender records a debt and the borrower accepts it. Returns the debt's id."""
    debt_id = create_debt(lender_client, borrower_tag, "lender", amount).json()["id"]
    borrower_client.patch(reverse("a_debt", args=[debt_id]), data={"status": "confirmed"}, format="json")
    return debt_id


class Test_repayment_create_by_lender_waits_for_borrower(APITestCase):
    def test_037_repayment_create_by_lender_waits_for_borrower(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt_id = confirmed_debt(self.client, sam, "sam")
        response = self.client.post(reverse("debt_repayments", args=[debt_id]), data={"amount": "15.00"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()["status"], "pending")
        self.assertEqual(sam.get(reverse("a_debt", args=[debt_id])).json()["remaining"], "35.00")
