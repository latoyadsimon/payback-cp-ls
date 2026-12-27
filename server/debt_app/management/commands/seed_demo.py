"""
Day 5: python manage.py seed_demo

Wipes the demo account's data and builds it again. Safe to run any time: real users
are never touched. Cron runs it every night on EC2, so visitors' clicks don't stick.
"""

from django.core.management.base import BaseCommand

from debt_app.demo import reset_demo


class Command(BaseCommand):
    help = "Resets the shared demo account (and its made-up friends) to fresh sample data."

    def handle(self, *args, **options):
        alex = reset_demo()
        self.stdout.write(self.style.SUCCESS(f"Demo account @{alex.tag} is ready with {alex.debts_lent.count() + alex.debts_owed.count()} debts."))