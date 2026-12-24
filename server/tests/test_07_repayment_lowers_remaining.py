"""
User story: As a borrower, I want each confirmed repayment to lower what I still owe so that
we both see the same balance.

The test creates a confirmed $35.00 debt from "jordan" (lender) to "sam" (borrower), then a
$15.00 repayment that both of them agreed to (status "confirmed"). Day 4: only confirmed
repayments count.

The debt's total_repaid must be 15.00 and its remaining balance must be 20.00.
"""

from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase

from debt_app.models import Debt, Repayment
from user_app.models import AppUser


def make_user(email="fr@fr.com", tag="fr", password="payback-123"):
    """Creates a user the same way the app will: through UserManager.create_user."""
    return AppUser.objects.create_user(email, password, tag=tag, display_name=tag.title())


def make_debt(lender, borrower, created_by, amount="35.00", status=Debt.Status.PENDING):
    """Creates a debt due in 7 days."""
    return Debt.objects.create(
        lender=lender,
        borrower=borrower,
        created_by=created_by,
        amount=Decimal(amount),
        reason="Car repair",
        due_date=date.today() + timedelta(days=7),
        status=status,
    )


class Test_repayment_lowers_remaining(TestCase):
    def test_007_repayment_lowers_remaining(self):
        jordan = make_user("jordan@fr.com", "jordan")
        sam = make_user("sam@fr.com", "sam")
        debt = make_debt(jordan, sam, created_by=sam, status=Debt.Status.CONFIRMED)
        Repayment.objects.create(debt=debt, recorded_by=sam, amount=Decimal("15.00"), status=Repayment.Status.CONFIRMED)
        with self.subTest():
            self.assertEqual(debt.total_repaid, Decimal("15.00"))
        self.assertEqual(debt.remaining, Decimal("20.00"))
