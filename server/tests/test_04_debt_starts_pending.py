"""
User story: As a lender, I want a debt I record to wait for my friend's confirmation so that
nothing counts until we both agree.

The test creates "jordan" and "sam", then Jordan records that Sam owes him $10 without
giving a status.

The debt's status must be "pending".
"""

from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase

from debt_app.models import Debt
from user_app.models import AppUser


def make_user(email="fr@fr.com", tag="fr", password="payback-123"):
    """Creates a user the same way the app will: through UserManager.create_user."""
    return AppUser.objects.create_user(email, password, tag=tag, display_name=tag.title())


class Test_debt_starts_pending(TestCase):
    def test_004_debt_starts_pending(self):
        jordan = make_user("jordan@fr.com", "jordan")
        sam = make_user("sam@fr.com", "sam")
        debt = Debt.objects.create(
            lender=jordan, borrower=sam, created_by=jordan,
            amount=Decimal("10.00"), reason="Lunch",
            due_date=date.today() + timedelta(days=7),
        )
        self.assertEqual(debt.status, Debt.Status.PENDING)
