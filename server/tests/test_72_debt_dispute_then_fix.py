"""
User story: As a lender, if my friend disputes a debt I recorded, I want to fix it so that they
can review it again instead of it being stuck.

Jordan records lending Sam $35.00. Sam disputes it with {"status": "disputed", "dispute_note":
"It was $30"}. Jordan sends a PATCH request to "a_debt" with {"amount": "30.00"}, then Sam
accepts it.

The dispute must respond with 200 and status "disputed". The fix must respond with 200, status
"pending" and an empty dispute_note. After Sam accepts, the debt must be "confirmed" for $30.00.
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


class Test_debt_dispute_then_fix(APITestCase):
    def test_072_debt_dispute_then_fix(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        url = reverse("a_debt", args=[create_debt(self.client, "sam").json()["id"]])
        dispute = sam.patch(url, data={"status": "disputed", "dispute_note": "It was $30"}, format="json")
        fix = self.client.patch(url, data={"amount": "30.00"}, format="json")
        sam.patch(url, data={"status": "confirmed"}, format="json")
        debt = sam.get(url).json()
        with self.subTest():
            self.assertEqual(dispute.status_code, 200)
            self.assertEqual(dispute.json()["status"], "disputed")
            self.assertEqual(fix.status_code, 200)
            self.assertEqual(fix.json()["status"], "pending")
            self.assertEqual(fix.json()["dispute_note"], "")
            self.assertEqual(debt["status"], "confirmed")
        self.assertEqual(debt["amount"], "30.00")
