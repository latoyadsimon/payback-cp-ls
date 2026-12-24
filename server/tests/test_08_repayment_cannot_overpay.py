"""
User story: As a borrower, I can't record paying back more than I owe so that a typo can't
turn a debt into a credit.

The test creates a confirmed $35.00 debt from "jordan" to "sam", then builds (but does not save)
a $50.00 repayment and runs full_clean().

full_clean() must raise a ValidationError whose error dictionary has an "amount" key.
"""

from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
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


class Test_repayment_cannot_overpay(TestCase):
    def test_008_repayment_cannot_overpay(self):
        jordan = make_user("jordan@fr.com", "jordan")
        sam = make_user("sam@fr.com", "sam")
        debt = make_debt(jordan, sam, created_by=sam, status=Debt.Status.CONFIRMED)
        repayment = Repayment(debt=debt, recorded_by=sam, amount=Decimal("50.00"))
        with self.assertRaises(ValidationError) as error:
            repayment.full_clean()
        self.assertIn("amount", error.exception.message_dict)
