"""
User story: As a lender, once my friend confirms a debt I want it kept so that nobody can make a
real debt quietly disappear.

Jordan lends to Sam and Sam confirms it. Jordan then sends a DELETE request to "a_debt".

The endpoint must respond with 400 and the debt must still exist.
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


def confirmed_debt(lender_client, borrower_client, borrower_tag, amount="35.00"):
    """The lender records a debt and the borrower accepts it. Returns the debt's id."""
    debt_id = create_debt(lender_client, borrower_tag, "lender", amount).json()["id"]
    borrower_client.patch(reverse("a_debt", args=[debt_id]), data={"status": "confirmed"}, format="json")
    return debt_id


class Test_debt_cancel_fail_confirmed(APITestCase):
    def test_035_debt_cancel_fail_confirmed(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt_id = confirmed_debt(self.client, sam, "sam")
        response = self.client.delete(reverse("a_debt", args=[debt_id]))
        with self.subTest():
            self.assertEqual(response.status_code, 400)
        self.assertTrue(Debt.objects.filter(pk=debt_id).exists())
