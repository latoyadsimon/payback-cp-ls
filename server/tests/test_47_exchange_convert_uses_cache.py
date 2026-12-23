"""
User story: As the app owner, I want exchange rates cached in Redis so that Payback doesn't
spend its 1,500 free API calls a month on every page load.

requests.get is MOCKED (replaced with a fake), so the test never touches the internet. The test
converts 10.00 USD to EUR twice.

Both answers must be Decimal("9.00"), and the fake requests.get must have been called only
ONCE: the second answer came from the cache.
"""

from decimal import Decimal
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings

from debt_app.exchange import convert


def fake_rates_response(mock_get):
    """Makes the mocked requests.get return what ExchangeRate-API sends for base USD."""
    mock_get.return_value.json.return_value = {
        "result": "success",
        "base_code": "USD",
        "conversion_rates": {"USD": 1, "EUR": 0.9, "GBP": 0.8},
    }


@override_settings(EXCHANGE_RATE_API_KEY="test-key")
class Test_exchange_convert_uses_cache(TestCase):
    @patch("debt_app.exchange.requests.get")
    def test_047_exchange_convert_uses_cache(self, mock_get):
        cache.delete("rates:USD")
        fake_rates_response(mock_get)
        first = convert(Decimal("10.00"), "USD", "EUR")
        second = convert(Decimal("10.00"), "usd", "eur")
        with self.subTest():
            self.assertEqual(first, Decimal("9.00"))
            self.assertEqual(second, Decimal("9.00"))
        self.assertEqual(mock_get.call_count, 1)
