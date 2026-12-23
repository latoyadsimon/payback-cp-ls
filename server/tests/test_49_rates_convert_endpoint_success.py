"""
User story: As a user adding a debt in another currency, I want to see what it's worth in my
home currency before I save it.

The test registers "jordan" and sends a GET request to the endpoint named "convert_currency" with
?amount=35&from=USD&to=GBP (requests.get is mocked).

The endpoint must respond with 200 and {"amount": "35", "from": "USD", "to": "GBP", "result": "28.00"}.
"""

from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase


def register(client, email="jordan@fr.com", tag="jordan", password="payback-123"):
    """Registers a user through the API. The client keeps the login cookies it gets back."""
    return client.post(
        reverse("register"),
        data={"email": email, "password": password, "tag": tag, "display_name": tag.title()},
        format="json",
    )


def fake_rates_response(mock_get):
    """Makes the mocked requests.get return what ExchangeRate-API sends for base USD."""
    mock_get.return_value.json.return_value = {
        "result": "success",
        "base_code": "USD",
        "conversion_rates": {"USD": 1, "EUR": 0.9, "GBP": 0.8},
    }


@override_settings(EXCHANGE_RATE_API_KEY="test-key")
class Test_rates_convert_endpoint_success(APITestCase):
    @patch("debt_app.exchange.requests.get")
    def test_049_rates_convert_endpoint_success(self, mock_get):
        cache.delete("rates:USD")
        fake_rates_response(mock_get)
        register(self.client)
        response = self.client.get(reverse("convert_currency"), {"amount": "35", "from": "USD", "to": "GBP"})
        with self.subTest():
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"amount": "35", "from": "USD", "to": "GBP", "result": "28.00"})
