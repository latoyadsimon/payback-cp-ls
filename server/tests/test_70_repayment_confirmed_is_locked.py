"""
User story: As a lender, once we both agreed on a repayment I don't want it changed or removed
by one person so that our record stays honest.

Jordan lends Sam $35.00 and Sam accepts it. Sam records "15.00" and Jordan confirms it. Sam
then sends a PATCH request to "a_repayment" with {"amount": "35.00"} and a DELETE request.

Both must respond with 400, and remaining must still be "20.00".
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


class Test_repayment_confirmed_is_locked(APITestCase):
    def test_070_repayment_confirmed_is_locked(self):
        sam, debt_id = jordan_and_sam(self)
        repayment_id = record_repayment(sam, debt_id)
        url = reverse("a_repayment", args=[repayment_id])
        self.client.patch(url, data={"status": "confirmed"}, format="json")
        edit = sam.patch(url, data={"amount": "35.00"}, format="json")
        delete = sam.delete(url)
        with self.subTest():
            self.assertEqual(edit.status_code, 400)
            self.assertEqual(delete.status_code, 400)
        self.assertEqual(sam.get(reverse("a_debt", args=[debt_id])).json()["remaining"], "20.00")
