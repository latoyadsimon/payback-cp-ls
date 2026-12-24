"""
User story: As a user, if I mistype a friend's @tag I want to be told so that the debt isn't
sent to the wrong place.

The test registers "jordan", who records a debt with the friend_tag "nobody".

The endpoint must respond with 400 and a body that has a "friend_tag" key.
"""

from datetime import date, timedelta

from django.urls import reverse
from rest_framework.test import APITestCase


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


class Test_debt_create_fail_unknown_friend(APITestCase):
    def test_027_debt_create_fail_unknown_friend(self):
        register(self.client)
        response = create_debt(self.client, "nobody")
        with self.subTest():
            self.assertEqual(response.status_code, 400)
        self.assertIn("friend_tag", response.json())
