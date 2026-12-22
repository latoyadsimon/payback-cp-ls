"""
User story: As a lender, I want the honesty rating to reflect how someone really pays back so
that I can trust it.

The test creates Sam's history directly in the database: one debt paid ON TIME, one paid LATE,
one OVERDUE and unpaid, and one DISPUTED (which must not count).

honesty_for(sam) must report on_time 1, late 1, overdue 1, a score of 50
(100 x (1 + 0.5) / 3) and the label "Often late".
"""

from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from debt_app.honesty import honesty_for
from debt_app.models import Debt
from user_app.models import AppUser


class Test_honesty_rating_counts_history(TestCase):
    def test_045_honesty_rating_counts_history(self):
        jordan = AppUser.objects.create_user("jordan@fr.com", "payback-123", tag="jordan", display_name="Jordan")
        sam = AppUser.objects.create_user("sam@fr.com", "payback-123", tag="sam", display_name="Sam")
        now = timezone.now()
        today = timezone.localdate()

        def debt(status, due_in_days, paid_days_ago=None):
            Debt.objects.create(
                lender=jordan, borrower=sam, created_by=jordan, amount=Decimal("10.00"),
                reason="Test", due_date=today + timedelta(days=due_in_days), status=status,
                paid_at=now - timedelta(days=paid_days_ago) if paid_days_ago is not None else None,
            )

        debt(Debt.Status.PAID, due_in_days=-5, paid_days_ago=10)  # paid 5 days early -> on time
        debt(Debt.Status.PAID, due_in_days=-10, paid_days_ago=2)  # paid 8 days late  -> late
        debt(Debt.Status.CONFIRMED, due_in_days=-3)  # past due, unpaid -> overdue
        debt(Debt.Status.DISPUTED, due_in_days=-30)  # disputed -> ignored
        honesty = honesty_for(sam)
        with self.subTest():
            self.assertEqual((honesty["on_time"], honesty["late"], honesty["overdue"]), (1, 1, 1))
        self.assertEqual(honesty["score"], 50)
        self.assertEqual(honesty["label"], "Often late")
