"""
User story: As a lender, I want to record that a friend owes me money so that it waits for their
confirmation.

The test registers "jordan" and "sam". Jordan sends a POST request to the endpoint named
"all_debts" with {"friend_tag": "sam", "i_am": "lender", "amount": "35.00", "currency": "USD",
"reason": "Car repair", "due_date": <7 days from today>}.

The endpoint must respond with 201. The debt must be "pending", with lender "jordan", borrower
"sam", created_by "jordan" and my_role "lender". Because it is pending, other_person must
include Sam's "honesty" rating.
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


class Test_debt_create_success(APITestCase):
    def test_026_debt_create_success(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        response = create_debt(self.client, "sam")
        debt = response.json()
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertEqual(debt["status"], "pending")
            self.assertEqual((debt["lender"], debt["borrower"], debt["created_by"]), ("jordan", "sam", "jordan"))
        self.assertEqual(debt["my_role"], "lender")
        self.assertIn("honesty", debt["other_person"])
