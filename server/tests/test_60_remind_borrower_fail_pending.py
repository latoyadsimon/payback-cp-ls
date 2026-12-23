"""
User story: As a lender, I can only send reminders for debts my friend has agreed to.

Jordan records a debt with Sam but Sam hasn't responded. Jordan's POST to "remind_borrower" must
respond with 400.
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


class Test_remind_borrower_fail_pending(APITestCase):
    def test_060_remind_borrower_fail_pending(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        debt_id = create_debt(self.client, "sam").json()["id"]
        response = self.client.post(reverse("remind_borrower", args=[debt_id]))
        self.assertEqual(response.status_code, 400)
