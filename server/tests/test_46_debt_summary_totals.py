"""
User story: As a user, I want the Dashboard to show what I owe, what I'm owed, and how many
requests are waiting for me so that I know where I stand at a glance.

Jordan lends Sam $35.00 (confirmed) and Sam pays back $15.00 (Jordan confirms it). Sam lends Jordan $10.00
(confirmed). Riley records a pending debt where Jordan is the borrower. Jordan then sends a GET
request to "debt_summary".

The endpoint must respond with 200 and {"you_owe": "10.00", "owed_to_you": "20.00",
"waiting_on_you": 1, "next_due": {...}}.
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



def confirm_latest_repayment(client, debt_id):
    """Day 4: the OTHER person confirms the newest repayment on a debt."""
    repayment_id = client.get(reverse("debt_repayments", args=[debt_id])).json()[0]["id"]
    return client.patch(reverse("a_repayment", args=[repayment_id]), data={"status": "confirmed"}, format="json")


class Test_debt_summary_totals(APITestCase):
    def test_046_debt_summary_totals(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        riley = APIClient()
        register(riley, "riley@fr.com", "riley")
        lent_id = confirmed_debt(self.client, sam, "sam")
        sam.post(reverse("debt_repayments", args=[lent_id]), data={"amount": "15.00"}, format="json")
        confirm_latest_repayment(self.client, lent_id)
        confirmed_debt(sam, self.client, "jordan", amount="10.00")
        create_debt(riley, "jordan")
        response = self.client.get(reverse("debt_summary"))
        summary = response.json()
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(summary["you_owe"], "10.00")
            self.assertEqual(summary["owed_to_you"], "20.00")
            self.assertEqual(summary["waiting_on_you"], 1)
        self.assertIsNotNone(summary["next_due"])
