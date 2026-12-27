"""
User story: As a user, I want the app to keep working when exchange rates can't be fetched so
that a debt in another currency still shows its real amount.

No rates are cached and the API key is blank in tests. Jordan records 50.00 EUR with Sam
(home USD). Sam sends a GET request to "a_debt" and to "all_notifications".

in_my_currency must have currency "USD" and available False, and the alert must still be
sent, without a conversion.
"""

from datetime import date, timedelta

from django.core.cache import cache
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



class Test_debt_in_my_currency_rate_unavailable(APITestCase):
    def test_086_debt_in_my_currency_rate_unavailable(self):
        cache.delete("rates:EUR")
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt = create_debt(self.client, "sam", amount="50.00", currency="EUR").json()
        seen_by_sam = sam.get(reverse("a_debt", args=[debt["id"]])).json()
        message = sam.get(reverse("all_notifications")).json()[0]["message"]
        with self.subTest():
            self.assertEqual(seen_by_sam["in_my_currency"]["currency"], "USD")
            self.assertFalse(seen_by_sam["in_my_currency"]["available"])
        self.assertNotIn("about", message)
