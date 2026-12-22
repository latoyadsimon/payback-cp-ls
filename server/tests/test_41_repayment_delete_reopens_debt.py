"""
User story: As a borrower, if I recorded a payment by mistake I want to remove it so that the
debt goes back to what I really owe.

Jordan lends Sam $35.00, Sam confirms it and records "35.00" (the debt becomes PAID). Sam then
sends a DELETE request to "a_repayment".

The endpoint must respond with 204. The debt must go back to "confirmed", with paid_at empty and
remaining "35.00".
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


class Test_repayment_delete_reopens_debt(APITestCase):
    def test_041_repayment_delete_reopens_debt(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt_id = confirmed_debt(self.client, sam, "sam")
        repayment_id = sam.post(
            reverse("debt_repayments", args=[debt_id]), data={"amount": "35.00"}, format="json"
        ).json()["id"]
        response = sam.delete(reverse("a_repayment", args=[repayment_id]))
        debt = sam.get(reverse("a_debt", args=[debt_id])).json()
        with self.subTest():
            self.assertEqual(response.status_code, 204)
            self.assertEqual(debt["status"], "confirmed")
            self.assertIsNone(debt["paid_at"])
        self.assertEqual(debt["remaining"], "35.00")
