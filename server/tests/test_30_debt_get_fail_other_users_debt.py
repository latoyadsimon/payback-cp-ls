"""
User story: As a user, I must not be able to see a debt between two other people, and I should
not even learn that it exists.

The test registers "jordan", "sam" and "riley". Riley lends to Sam. Jordan then sends a GET
request to "a_debt" with the id of Riley and Sam's debt.

The endpoint must respond with 404 (exactly as if the debt did not exist) and a body that has a
"detail" key.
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


class Test_debt_get_fail_other_users_debt(APITestCase):
    def test_030_debt_get_fail_other_users_debt(self):
        register(self.client)
        register(APIClient(), "sam@fr.com", "sam")
        riley = APIClient()
        register(riley, "riley@fr.com", "riley")
        debt_id = create_debt(riley, "sam").json()["id"]
        response = self.client.get(reverse("a_debt", args=[debt_id]))
        with self.subTest():
            self.assertEqual(response.status_code, 404)
        self.assertIn("detail", response.json())
