"""
User story: As a user who paused someone, I don't want new debt requests from them.

The test registers "jordan" and "sam". Sam PAUSES Jordan through "all_blocks", then Jordan tries
to record a debt with Sam.

The endpoint must respond with 400 and a body that has a "friend_tag" key, and no debt may
exist.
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


class Test_debt_create_fail_paused_by_friend(APITestCase):
    def test_028_debt_create_fail_paused_by_friend(self):
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        sam.post(reverse("all_blocks"), data={"blocked_tag": "jordan", "level": "pause"}, format="json")
        response = create_debt(self.client, "sam")
        with self.subTest():
            self.assertEqual(response.status_code, 400)
            self.assertEqual(Debt.objects.count(), 0)
        self.assertIn("friend_tag", response.json())
