"""
User story: As a lender, I want my Dashboard to tell me which repayments are waiting for me so
that nothing sits forgotten.

Jordan lends Sam $35.00 and Sam accepts it. Sam records "15.00". Jordan then sends a GET request
to "debt_summary".

"needs_attention" must have one item of kind "confirm_repayment" for that debt, and Sam's own
summary must have none.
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


def record_repayment(client, debt_id, amount="15.00"):
    """Records a repayment through the API. Returns its id."""
    return client.post(reverse("debt_repayments", args=[debt_id]), data={"amount": amount}, format="json").json()["id"]


def jordan_and_sam(test):
    """Jordan (test.client) lends Sam $35.00 and Sam accepts it. Returns (sam_client, debt_id)."""
    register(test.client)
    sam = APIClient()
    register(sam, "sam@fr.com", "sam")
    return sam, confirmed_debt(test.client, sam, "sam")


class Test_debt_summary_needs_attention(APITestCase):
    def test_074_debt_summary_needs_attention(self):
        sam, debt_id = jordan_and_sam(self)
        record_repayment(sam, debt_id)
        mine = self.client.get(reverse("debt_summary")).json()["needs_attention"]
        with self.subTest():
            self.assertEqual([(item["kind"], item["debt"]) for item in mine], [("confirm_repayment", debt_id)])
        self.assertEqual(sam.get(reverse("debt_summary")).json()["needs_attention"], [])
