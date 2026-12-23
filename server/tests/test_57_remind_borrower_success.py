"""
User story: As a lender, I want a "Send Reminder" button so that the app does the awkward part
of asking for my money back.

Jordan lends Sam $35.00 and Sam confirms it. Jordan sends a POST to "remind_borrower". The email
sender is mocked.

The endpoint must respond with 201 and kind "nudge". Sam must now have a "nudge" notification,
and the mocked send_email must have been called with Sam's email address.
"""

from datetime import date, timedelta
from unittest.mock import patch

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase


def register(client, email="jordan@fr.com", tag="jordan", password="payback-123"):
    """Registers a user through the API. The client keeps the login cookies it gets back."""
    return client.post(
        reverse("register"),
        data={"email": email, "password": password, "tag": tag, "display_name": tag.title()},
        format="json",
    )


def create_debt(client, friend_tag, i_am="lender", amount="35.00", currency="USD"):
    """Records a debt through the API, due in 7 days. Returns the response."""
    return client.post(
        reverse("all_debts"),
        data={
            "friend_tag": friend_tag,
            "i_am": i_am,
            "amount": amount,
            "currency": currency,
            "reason": "Car repair",
            "due_date": str(date.today() + timedelta(days=7)),
        },
        format="json",
    )


def confirmed_debt(lender_client, borrower_client, borrower_tag, amount="35.00", currency="USD"):
    """The lender records a debt and the borrower accepts it. Returns the debt's id."""
    debt_id = create_debt(lender_client, borrower_tag, "lender", amount, currency).json()["id"]
    borrower_client.patch(reverse("a_debt", args=[debt_id]), data={"status": "confirmed"}, format="json")
    return debt_id


class Test_remind_borrower_success(APITestCase):
    @patch("debt_app.notify.send_email", return_value=True)
    def test_057_remind_borrower_success(self, mock_send):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt_id = confirmed_debt(self.client, sam, "sam")
        response = self.client.post(reverse("remind_borrower", args=[debt_id]))
        kinds = [n["kind"] for n in sam.get(reverse("all_notifications")).json()]
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.json()["kind"], "nudge")
            self.assertIn("nudge", kinds)
        self.assertEqual(mock_send.call_args.args[0], "sam@fr.com")
