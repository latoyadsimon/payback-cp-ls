"""
User story: As a user whose home currency is USD, I want a debt sent in EUR shown in USD too
so that I understand how much it is.

Rates are put in the cache (1 EUR = 1.10 USD). Jordan (home EUR) records 50.00 EUR with Sam
(home USD). Sam sends a GET request to the endpoint named "a_debt".

in_my_currency must be USD 55.00 at rate 1.1000, while amount and currency stay 50.00 EUR.
Jordan, whose home currency is EUR, must get in_my_currency = None.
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



# Fake rates put straight into the cache, so get_rates() never calls the API.
FAKE_EUR_RATES = {"EUR": 1, "USD": 1.1}


class Test_debt_shows_amount_in_my_currency(APITestCase):
    def setUp(self):
        cache.set("rates:EUR", FAKE_EUR_RATES)

    def tearDown(self):
        cache.delete("rates:EUR")

    def test_084_debt_shows_amount_in_my_currency(self):
        register(self.client)
        self.client.patch(reverse("me"), data={"home_currency": "EUR"}, format="json")
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt = create_debt(self.client, "sam", amount="50.00", currency="EUR").json()
        seen_by_sam = sam.get(reverse("a_debt", args=[debt["id"]])).json()
        mine = seen_by_sam["in_my_currency"]
        with self.subTest():
            self.assertEqual(seen_by_sam["amount"], "50.00")
            self.assertEqual(seen_by_sam["currency"], "EUR")
            self.assertEqual(mine["currency"], "USD")
            self.assertEqual(mine["amount"], "55.00")
            self.assertEqual(mine["rate"], "1.1000")
        self.assertIsNone(debt["in_my_currency"])
