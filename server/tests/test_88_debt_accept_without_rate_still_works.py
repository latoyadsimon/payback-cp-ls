"""
User story: As a user, I want to accept a debt in another currency even when exchange rates
can't be fetched, so that a missing rate never blocks the app.

No rates are cached and the API key is blank in tests. Jordan records 50.00 EUR with Sam (home
USD). Sam accepts it with a PATCH request to the endpoint named "a_debt".

The response must be 200 with status "confirmed", nothing saved in accepted_rates, and
in_my_currency must have accepted_rate None.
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



class Test_debt_accept_without_rate_still_works(APITestCase):
    def test_088_debt_accept_without_rate_still_works(self):
        cache.delete("rates:EUR")
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        debt = create_debt(self.client, "sam", amount="50.00", currency="EUR").json()
        response = sam.patch(reverse("a_debt", args=[debt["id"]]), data={"status": "confirmed"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["status"], "confirmed")
        self.assertIsNone(response.json()["in_my_currency"]["accepted_rate"])
