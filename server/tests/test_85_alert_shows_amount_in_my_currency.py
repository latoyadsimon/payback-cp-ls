"""
User story: As a user whose home currency is USD, I want alerts about a EUR debt to say what it
is in USD so that I don't have to convert it myself.

Rates are put in the cache (1 EUR = 1.10 USD). Jordan (home EUR) records 50.00 EUR with Sam.
Sam sends a GET request to the endpoint named "all_notifications".

The message must say "50.00 EUR is about 55.00 USD" and that the debt stays in EUR.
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


class Test_alert_shows_amount_in_my_currency(APITestCase):
    def setUp(self):
        cache.set("rates:EUR", FAKE_EUR_RATES)

    def tearDown(self):
        cache.delete("rates:EUR")

    def test_085_alert_shows_amount_in_my_currency(self):
        register(self.client)
        self.client.patch(reverse("me"), data={"home_currency": "EUR"}, format="json")
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        create_debt(self.client, "sam", amount="50.00", currency="EUR")
        message = sam.get(reverse("all_notifications")).json()[0]["message"]
        with self.subTest():
            self.assertIn("50.00 EUR is about 55.00 USD", message)
        self.assertIn("The debt stays in EUR", message)
