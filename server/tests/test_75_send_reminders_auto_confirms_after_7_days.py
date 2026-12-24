"""
User story: As a borrower, I don't want my repayment stuck forever if my friend never answers,
so Payback warns them on day 5 and confirms it on day 7.

The test creates a confirmed $35.00 debt and three pending repayments recorded by Sam: one
submitted 2 days ago, one 5 days ago and one 7 days ago, plus a DISPUTED one from 10 days ago.
Then it runs "python manage.py send_reminders".

Only the 7-day one becomes "confirmed" (remaining 25.00), the 5-day one sends Jordan an
"auto_soon" warning, and the 2-day and disputed ones are left alone.
"""

from datetime import date, timedelta
from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from debt_app.models import Debt, Notification, Repayment
from user_app.models import AppUser


class Test_send_reminders_auto_confirms_after_7_days(TestCase):
    def test_075_send_reminders_auto_confirms_after_7_days(self):
        jordan = AppUser.objects.create_user("jordan@fr.com", "payback-123", tag="jordan", display_name="Jordan")
        sam = AppUser.objects.create_user("sam@fr.com", "payback-123", tag="sam", display_name="Sam")
        debt = Debt.objects.create(
            lender=jordan, borrower=sam, created_by=jordan, amount=Decimal("35.00"), reason="Car repair",
            due_date=date.today() + timedelta(days=20), status=Debt.Status.CONFIRMED,
        )
        now = timezone.now()

        def repayment(days_ago, status=Repayment.Status.PENDING):
            return Repayment.objects.create(debt=debt, recorded_by=sam, amount=Decimal("10.00"), status=status,
                                            submitted_at=now - timedelta(days=days_ago))

        fresh, warned, old = repayment(2), repayment(5), repayment(7)
        disputed = repayment(10, Repayment.Status.DISPUTED)
        call_command("send_reminders", stdout=StringIO())
        for item in (fresh, warned, old, disputed):
            item.refresh_from_db()
        with self.subTest():
            self.assertEqual(old.status, "confirmed")
            self.assertEqual((fresh.status, warned.status, disputed.status), ("pending", "pending", "disputed"))
            self.assertTrue(Notification.objects.filter(user=jordan, kind=Notification.Kind.AUTO_SOON).exists())
        self.assertEqual(debt.remaining, Decimal("25.00"))
