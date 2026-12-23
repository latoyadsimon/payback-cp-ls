"""
Day 3: python manage.py send_reminders

Run once a day (Day 5 sets this up with cron on EC2). For every CONFIRMED debt it
reminds the borrower:
  - 3 days before the due date   (due_soon)
  - on the due date              (due_today)
  - every 3 days while overdue   (overdue)
Running it twice on the same day does not send duplicates.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone

from debt_app.models import Debt, Notification
from debt_app.notify import money, notify


def reminder_for(debt, today):
    """Returns (kind, message) if this debt needs a reminder today, otherwise None."""
    days_left = (debt.due_date - today).days
    lender = debt.lender.display_name
    if days_left == 3:
        return Notification.Kind.DUE_SOON, f"Heads up: {money(debt)} to {lender} is due in 3 days ({debt.due_date})."
    if days_left == 0:
        return Notification.Kind.DUE_TODAY, f"Today's the day: {money(debt)} to {lender} is due."
    if days_left < 0 and -days_left % 3 == 0:
        return Notification.Kind.OVERDUE, f"{money(debt)} to {lender} is {-days_left} days overdue."
    return None


class Command(BaseCommand):
    help = "Sends due-date reminders for confirmed debts (in-app + email)."

    def handle(self, *args, **options):
        today = timezone.localdate()
        sent = 0
        for debt in Debt.objects.filter(status=Debt.Status.CONFIRMED).select_related("lender", "borrower"):
            reminder = reminder_for(debt, today)
            if reminder is None:
                continue
            kind, message = reminder
            already = Notification.objects.filter(debt=debt, kind=kind, created_at__date=today).exists()
            if already:
                continue
            notify(debt.borrower, debt, kind, message)
            sent += 1
        self.stdout.write(self.style.SUCCESS(f"Sent {sent} reminder(s) for {today}."))