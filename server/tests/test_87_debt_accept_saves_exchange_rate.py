"""
User story: As a borrower, I want to see what the debt was worth on the day I accepted it so
that a later rate change can't confuse me about what I owe.

Rates are put in the cache (1 EUR = 1.10 USD). Jordan (home EUR) records 50.00 EUR with Sam
(home USD) and Sam accepts it. Then the rate changes to 1.00 in the cache. Sam sends a GET
request to the endpoint named "a_debt".

in_my_currency must show accepted_rate 1.1000 and accepted_amount 55.00 (the day it was
accepted), the amount at today's rate (50.00 USD), and the debt must still be 50.00 EUR.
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



class Test_debt_accept_saves_exchange_rate(APITestCase):
    def tearDown(self):
        cache.delete("rates:EUR")

    def test_087_debt_accept_saves_exchange_rate(self):
        cache.set("rates:EUR", {"EUR": 1, "USD": 1.1})
        register(self.client)
        self.client.patch(reverse("me"), data={"home_currency": "EUR"}, format="json")
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt = create_debt(self.client, "sam", amount="50.00", currency="EUR").json()
        sam.patch(reverse("a_debt", args=[debt["id"]]), data={"status": "confirmed"}, format="json")
        cache.set("rates:EUR", {"EUR": 1, "USD": 1.0})  # the euro gets weaker
        seen_by_sam = sam.get(reverse("a_debt", args=[debt["id"]])).json()
        mine = seen_by_sam["in_my_currency"]
        with self.subTest():
            self.assertEqual(mine["accepted_rate"], "1.1000")
            self.assertEqual(mine["accepted_amount"], "55.00")
            self.assertEqual(mine["amount"], "50.00")
            self.assertEqual(seen_by_sam["amount"], "50.00")
        self.assertEqual(seen_by_sam["currency"], "EUR")
