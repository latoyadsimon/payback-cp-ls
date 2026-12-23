"""
User story: As a user whose home currency is USD, I want a debt recorded in euros counted in
dollars on my Dashboard so that the totals make sense.

Jordan lends Sam 100.00 EUR and Sam confirms it. Jordan's home currency is USD. With the mocked
rate 1 EUR = 1.1 USD, a GET request to "debt_summary" must show home_currency "USD",
owed_to_you "110.00" and rates_ok true.
"""

from datetime import date, timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings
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


def confirmed_debt(lender_client, borrower_client, borrower_tag, amount="35.00", currency="USD"):
    """The lender records a debt and the borrower accepts it. Returns the debt's id."""
    debt_id = create_debt(lender_client, borrower_tag, "lender", amount, currency).json()["id"]
    borrower_client.patch(reverse("a_debt", args=[debt_id]), data={"status": "confirmed"}, format="json")
    return debt_id


def fake_rates_response(mock_get):
    """Makes the mocked requests.get return what ExchangeRate-API sends for base EUR."""
    mock_get.return_value.json.return_value = {
        "result": "success",
        "base_code": "EUR",
        "conversion_rates": {"EUR": 1, "USD": 1.1},
    }


@override_settings(EXCHANGE_RATE_API_KEY="test-key")
class Test_debt_summary_converts_currency(APITestCase):
    @patch("debt_app.exchange.requests.get")
    def test_051_debt_summary_converts_currency(self, mock_get):
        cache.delete("rates:EUR")
        fake_rates_response(mock_get)
        register(self.client)
        sam = APIClient()
        register(sam, "sam@fr.com", "sam")
        confirmed_debt(self.client, sam, "sam", amount="100.00", currency="EUR")
        summary = self.client.get(reverse("debt_summary")).json()
        with self.subTest():
            self.assertEqual(summary["home_currency"], "USD")
            self.assertEqual(summary["owed_to_you"], "110.00")
        self.assertTrue(summary["rates_ok"])
