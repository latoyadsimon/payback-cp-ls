# debt_app/notify.py
# Create server/debt_app/notify.py. Every notification in the app is created by this one function, so the “in-app always, email if allowed” rule lives in exactly one place.

"""
Day 3: the one place that creates notifications.
Every reminder goes to the in-app inbox. If the user has reminders turned on,
we also try to email them through Resend.
"""

from .emails import send_email
from .models import Notification


def notify(user, debt, kind, message, email=True):
    note = Notification.objects.create(user=user, debt=debt, kind=kind, message=message)
    if email and user.reminders_enabled:
        note.emailed = send_email(user.email, f"Payback: {note.get_kind_display()}", message)
        if note.emailed:
            note.save(update_fields=["emailed"])
    return note


def money(debt, amount=None):
    """Formats an amount like "35.00 USD"."""
    return f"{amount if amount is not None else debt.remaining} {debt.currency}"