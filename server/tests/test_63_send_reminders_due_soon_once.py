"""
User story: As a borrower, I want a heads-up 3 days before a debt is due, and only one.

A confirmed debt is due in 3 days. The test runs `python manage.py send_reminders` TWICE.
Sam must have exactly one notification, of kind "due_soon", and the email must be sent once.
"""

from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from debt_app.models import Debt, Notification
from user_app.models import AppUser


def make_debt(due_in_days, reminders_enabled=True):
    """Creates Jordan (lender), Sam (borrower) and a CONFIRMED $35 debt due in `due_in_days` days."""
    jordan = AppUser.objects.create_user("jordan@fr.com", "payback-123", tag="jordan", display_name="Jordan")
    sam = AppUser.objects.create_user(
        "sam@fr.com", "payback-123", tag="sam", display_name="Sam", reminders_enabled=reminders_enabled
    )
    return Debt.objects.create(
        lender=jordan, borrower=sam, created_by=jordan, amount=Decimal("35.00"), reason="Car repair",
        due_date=timezone.localdate() + timedelta(days=due_in_days), status=Debt.Status.CONFIRMED,
    )


class Test_send_reminders_due_soon_once(TestCase):
    @patch("debt_app.notify.send_email", return_value=True)
    def test_063_send_reminders_due_soon_once(self, mock_send):
        debt = make_debt(due_in_days=3)
        call_command("send_reminders", stdout=StringIO())
        call_command("send_reminders", stdout=StringIO())
        notes = Notification.objects.filter(user=debt.borrower)
        with self.subTest():
            self.assertEqual(notes.count(), 1)
            self.assertEqual(notes.first().kind, "due_soon")
        self.assertEqual(mock_send.call_count, 1)
