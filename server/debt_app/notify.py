# # debt_app/notify.py
# # Create server/debt_app/notify.py. Every notification in the app is created by this one function, so the “in-app always, email if allowed” rule lives in exactly one place.

# """
# Day 3: the one place that creates notifications.
# Every reminder goes to the in-app inbox. If the user has reminders turned on,
# we also try to email them through Resend.
# """

# from .emails import send_email
# from .models import Notification


# def notify(user, debt, kind, message, email=True):
#     note = Notification.objects.create(user=user, debt=debt, kind=kind, message=message)
#     # if email and user.reminders_enabled:
#     # Day 5: demo users have made-up addresses, so they never get emails.
#     if email and user.reminders_enabled and not user.is_demo:
#         note.emailed = send_email(user.email, f"Payback: {note.get_kind_display()}", message)
#         if note.emailed:
#             note.save(update_fields=["emailed"])
#     return note


# def money(debt, amount=None):
#     """Formats an amount like "35.00 USD"."""
#     return f"{amount if amount is not None else debt.remaining} {debt.currency}"


"""
Day 3: the one place that creates notifications.
Every reminder goes to the in-app inbox. If the user has reminders turned on,
we also try to email them through Resend.
"""

from .emails import send_email
from .exchange import ExchangeRateError, convert
from .models import Notification


def notify(user, debt, kind, message, email=True, amount=None):
    # Day 5: if the debt is in another currency, add what it's worth in theirs.
    message += currency_note(user, debt, debt.amount if amount is None else amount)
    note = Notification.objects.create(user=user, debt=debt, kind=kind, message=message)
    # Day 5: demo users have made-up addresses, so they never get emails.
    if email and user.reminders_enabled and not user.is_demo:
        note.emailed = send_email(user.email, f"Payback: {note.get_kind_display()}", message)
        if note.emailed:
            note.save(update_fields=["emailed"])
    return note


def money(debt, amount=None):
    """Formats an amount like "35.00 USD"."""
    return f"{amount if amount is not None else debt.remaining} {debt.currency}"


def currency_note(user, debt, amount):
    """
    Day 5: " (50.00 EUR is about 54.10 USD at today's rate. The debt stays in EUR.)"
    Empty when the debt is already in the user's home currency, or the rate isn't available.
    """
    home = user.home_currency
    if debt.currency == home:
        return ""
    try:
        converted = convert(amount, debt.currency, home)
    except ExchangeRateError:
        return ""
    return (f" ({amount} {debt.currency} is about {converted} {home} at today's rate. "
            f"The debt stays in {debt.currency}.)")