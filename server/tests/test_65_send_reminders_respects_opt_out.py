"""
User story: As a user who turned reminders off in Settings, I still see reminders in the app
but I don't get emails.

Sam has reminders_enabled=False and a debt due today. After send_reminders, Sam must have one
in-app notification with emailed false, and send_email must not have been called.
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


class Test_send_reminders_respects_opt_out(TestCase):
    @patch("debt_app.notify.send_email", return_value=True)
    def test_065_send_reminders_respects_opt_out(self, mock_send):
        debt = make_debt(due_in_days=0, reminders_enabled=False)
        call_command("send_reminders", stdout=StringIO())
        note = Notification.objects.get(user=debt.borrower)
        with self.subTest():
            self.assertFalse(note.emailed)
        mock_send.assert_not_called()
