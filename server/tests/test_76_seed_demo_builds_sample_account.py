"""
User story: As a visitor, I want the demo account to look like it has lent and borrowed for a
while so that I can see every page filled in without clicking through everything myself.

The test runs "python manage.py seed_demo" twice, then checks the demo account (@demo).

The demo must have 9 debts covering pending, confirmed, paid, disputed and declined, and its
Dashboard must list 3 things that need attention. Running it a second time must give exactly
the same data (a reset, not a copy): still 6 demo users in total.
"""

from io import StringIO

from django.core.management import call_command
from django.db.models import Q
from django.test import TestCase

from debt_app.models import Debt
from debt_app.views import needs_attention
from user_app.models import AppUser


class Test_seed_demo_builds_sample_account(TestCase):
    def test_076_seed_demo_builds_sample_account(self):
        call_command("seed_demo", stdout=StringIO())
        call_command("seed_demo", stdout=StringIO())
        alex = AppUser.objects.get(tag="demo")
        debts = Debt.objects.filter(Q(lender=alex) | Q(borrower=alex))
        with self.subTest():
            self.assertTrue(alex.is_demo)
            self.assertEqual(debts.count(), 9)
            self.assertEqual(set(debts.values_list("status", flat=True)),
                             {"pending", "confirmed", "paid", "disputed", "declined"})
            self.assertEqual(len(needs_attention(alex)), 3)
        self.assertEqual(AppUser.objects.filter(is_demo=True).count(), 6)
