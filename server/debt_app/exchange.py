# debt_app/exchange.py (External API #1)

"""
External API #1: ExchangeRate-API (https://www.exchangerate-api.com).

Called only from the server with `requests`, so the API key stays secret.
Responses are cached in Redis, so we don't spend our 1,500 free requests a
month calling it on every page load.
"""

from decimal import ROUND_HALF_UP, Decimal

import requests
from django.conf import settings
from django.core.cache import cache

BASE_URL = "https://v6.exchangerate-api.com/v6"


class ExchangeRateError(Exception):
    """Raised when rates can't be fetched (no key, network down, bad currency)."""


def get_rates(base):
    """Returns {"EUR": 0.92, "GBP": 0.79, ...}: how much of each currency 1 `base` buys."""
    base = base.upper()
    cache_key = f"rates:{base}"

    rates = cache.get(cache_key)  # 1) look in Redis first
    if rates is not None:
        return rates

    if not settings.EXCHANGE_RATE_API_KEY:
        raise ExchangeRateError("EXCHANGE_RATE_API_KEY is not set.")
    try:  # 2) not cached: ask the API
        response = requests.get(f"{BASE_URL}/{settings.EXCHANGE_RATE_API_KEY}/latest/{base}", timeout=10)
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        raise ExchangeRateError(f"Could not reach the exchange-rate service: {error}")
    if data.get("result") != "success":
        raise ExchangeRateError(f"Exchange-rate service error: {data.get('error-type', 'unknown')}")

    rates = data["conversion_rates"]
    cache.set(cache_key, rates, settings.EXCHANGE_RATE_CACHE_SECONDS)  # 3) save for next time
    return rates


# def convert(amount, from_currency, to_currency):
#     """Converts a Decimal amount between currencies, rounded to cents."""
def convert(amount, from_currency, to_currency, places="0.01"):
    """Converts a Decimal amount between currencies, rounded to cents (or to `places`)."""

    from_currency, to_currency = from_currency.upper(), to_currency.upper()
    if from_currency == to_currency:
        return amount
    rates = get_rates(from_currency)
    if to_currency not in rates:
        raise ExchangeRateError(f"Unknown currency: {to_currency}")
    rate = Decimal(str(rates[to_currency]))
    # return (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return (amount * rate).quantize(Decimal(places), rounding=ROUND_HALF_UP)


def rates_snapshot(debt):
    """
    Day 5: today's rate from the debt's currency to each person's home currency, saved on
    the debt when it's accepted, e.g. {"USD": "1.082100"}. A person whose home currency is
    the debt's currency needs no rate. If a rate can't be fetched, it's simply left out.
    """
    snapshot = {}
    for person in (debt.lender, debt.borrower):
        home = person.home_currency
        if home == debt.currency or home in snapshot:
            continue
        try:
            snapshot[home] = str(convert(Decimal("1"), debt.currency, home, places="0.000001"))
        except ExchangeRateError:
            pass
    return snapshot