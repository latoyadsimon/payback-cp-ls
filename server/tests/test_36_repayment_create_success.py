"""
User story: As a borrower, I want to record that I paid some money back so that my balance goes
down for both of us.

Jordan lends Sam $35.00 and Sam confirms it. Sam sends a POST request to the endpoint named
"debt_repayments" with {"amount": "15.00", "note": "Cash"}.

The endpoint must respond with 201 and the repayment's recorded_by must be "sam". A GET request
to "a_debt" must then show a remaining balance of "20.00".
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


class Test_repayment_create_success(APITestCase):
    def test_036_repayment_create_success(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt_id = confirmed_debt(self.client, sam, "sam")
        response = sam.post(
            reverse("debt_repayments", args=[debt_id]), data={"amount": "15.00", "note": "Cash"}, format="json"
        )
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()["recorded_by"], "sam")
        self.assertEqual(self.client.get(reverse("a_debt", args=[debt_id])).json()["remaining"], "20.00")
