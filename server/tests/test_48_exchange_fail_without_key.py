"""
User story: As a developer, if I forget to put EXCHANGE_RATE_API_KEY in my .env file I want a
clear error, not a confusing crash.

With the key set to "" and nothing cached, converting USD to EUR must raise ExchangeRateError.
"""

from decimal import Decimal

from django.core.cache import cache
from django.test import TestCase, override_settings

from debt_app.exchange import ExchangeRateError, convert


@override_settings(EXCHANGE_RATE_API_KEY="")
class Test_exchange_fail_without_key(TestCase):
    def test_048_exchange_fail_without_key(self):
        cache.delete("rates:USD")
        with self.assertRaises(ExchangeRateError):
            convert(Decimal("10.00"), "USD", "EUR")
