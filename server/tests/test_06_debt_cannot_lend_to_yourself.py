"""
User story: As a user, I can't owe money to myself, so a debt must always be between two
different people.

The test creates "sam", then tries to save a debt where Sam is both the lender and the
borrower, skipping full_clean() on purpose.

PostgreSQL itself must refuse the row with an IntegrityError, because of the
lender_is_not_borrower CheckConstraint.
"""

from datetime import date, timedelta
from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase

from debt_app.models import Debt
from user_app.models import AppUser


def make_user(email="fr@fr.com", tag="fr", password="payback-123"):
    """Creates a user the same way the app will: through UserManager.create_user."""
    return AppUser.objects.create_user(email, password, tag=tag, display_name=tag.title())


class Test_debt_cannot_lend_to_yourself(TestCase):
    def test_006_debt_cannot_lend_to_yourself(self):
        sam = make_user("sam@fr.com", "sam")
        with self.assertRaises(IntegrityError):
            Debt.objects.create(
                lender=sam, borrower=sam, created_by=sam,
                amount=Decimal("5.00"), reason="Oops",
                due_date=date.today() + timedelta(days=7),
            )
