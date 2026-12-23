"""
User story: As a borrower, I want a reminder on the due date and every 3 days after it,
not every single day.

The test checks the reminder schedule for debts due today (due_today), 6 days ago (overdue)
and 4 days ago (nothing today), using a separate debt each time.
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


class Test_send_reminders_due_today_and_overdue(TestCase):
    @patch("debt_app.notify.send_email", return_value=False)
    def test_064_send_reminders_due_today_and_overdue(self, mock_send):
        cases = [(0, ["due_today"]), (-6, ["overdue"]), (-4, [])]
        for due_in_days, expected in cases:
            with self.subTest(due_in_days=due_in_days):
                # start each case with an empty database
                Debt.objects.all().delete()  # also deletes their notifications (CASCADE)
                AppUser.objects.all().delete()
                debt = make_debt(due_in_days)
                call_command("send_reminders", stdout=StringIO())
                kinds = list(Notification.objects.filter(debt=debt).values_list("kind", flat=True))
                self.assertEqual(kinds, expected)
