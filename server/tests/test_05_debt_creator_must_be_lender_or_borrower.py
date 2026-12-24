"""
User story: As a user, I want only the two people involved to record a debt between them so
that a stranger can't put a debt in my name.

The test creates "jordan", "sam" and "stranger", then builds (but does not save) a debt between
Jordan and Sam whose created_by is the stranger, and runs full_clean().

full_clean() must raise a ValidationError.
"""

from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from debt_app.models import Debt
from user_app.models import AppUser


def make_user(email="fr@fr.com", tag="fr", password="payback-123"):
    """Creates a user the same way the app will: through UserManager.create_user."""
    return AppUser.objects.create_user(email, password, tag=tag, display_name=tag.title())


class Test_debt_creator_must_be_lender_or_borrower(TestCase):
    def test_005_debt_creator_must_be_lender_or_borrower(self):
        jordan = make_user("jordan@fr.com", "jordan")
        sam = make_user("sam@fr.com", "sam")
        stranger = make_user("stranger@fr.com", "stranger")
        debt = Debt(
            lender=jordan, borrower=sam, created_by=stranger,
            amount=Decimal("5.00"), reason="Nope",
            due_date=date.today() + timedelta(days=7),
        )
        with self.assertRaises(ValidationError):
            debt.full_clean()
