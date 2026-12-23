"""
User story: As a user, if the exchange-rate service is down I want a clear message instead
of a broken page.

The mocked API answers {"result": "error", "error-type": "invalid-key"}. A GET request to
"convert_currency" with ?amount=35&from=USD&to=EUR must respond with 503 and a "detail" message.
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


@override_settings(EXCHANGE_RATE_API_KEY="test-key")
class Test_rates_convert_endpoint_fail_service_down(APITestCase):
    @patch("debt_app.exchange.requests.get")
    def test_050_rates_convert_endpoint_fail_service_down(self, mock_get):
        cache.delete("rates:USD")
        mock_get.return_value.json.return_value = {"result": "error", "error-type": "invalid-key"}
        register(self.client)
        response = self.client.get(reverse("convert_currency"), {"amount": "35", "from": "USD", "to": "EUR"})
        with self.subTest():
            self.assertEqual(response.status_code, 503)
        self.assertIn("invalid-key", response.json()["detail"])
