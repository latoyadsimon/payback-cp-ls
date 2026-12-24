"""
Day 3: python manage.py send_reminders

Run once a day (Day 5 sets this up with cron on EC2). For every CONFIRMED debt it
reminds the borrower:
  - 3 days before the due date   (due_soon)
  - on the due date              (due_today)
  - every 3 days while overdue   (overdue)
Running it twice on the same day does not send duplicates.

Day 4: it also handles repayments nobody has answered. On day 5 the person who has to
confirm gets a warning; on day 7 Payback confirms the repayment for them. Disputed
repayments are never confirmed automatically.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from debt_app.models import Debt, Notification, Repayment
from debt_app.notify import money, notify
from debt_app.views import confirm_repayment

WARN_AFTER = timedelta(days=5)
CONFIRM_AFTER = timedelta(days=7)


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


def handle_unanswered_repayments(now):
    """Day 4: returns (warned, confirmed) counts."""
    warned = confirmed = 0
    waiting = Repayment.objects.filter(status=Repayment.Status.PENDING).select_related(
        "debt__lender", "debt__borrower", "recorded_by")
    for repayment in waiting:
        age = now - repayment.submitted_at
        if age >= CONFIRM_AFTER:
            confirm_repayment(repayment)  # by_user=None: Payback confirms it
            confirmed += 1
        elif age >= WARN_AFTER and not repayment.auto_confirm_warned:
            debt = repayment.debt
            notify(repayment.other_person, debt, Notification.Kind.AUTO_SOON,
                   f"{repayment.recorded_by.display_name}'s repayment of {money(debt, repayment.amount)} for "
                   f"\"{debt.reason}\" will be confirmed automatically in 2 days. Dispute it now if it's wrong.")
            repayment.auto_confirm_warned = True
            repayment.save(update_fields=["auto_confirm_warned"])
            warned += 1
    return warned, confirmed


class Command(BaseCommand):
    help = "Sends due-date reminders and auto-confirms repayments nobody answered (in-app + email)."

    def handle(self, *args, **options):
        warned, confirmed = handle_unanswered_repayments(timezone.now())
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
        self.stdout.write(self.style.SUCCESS(
            f"Sent {sent} reminder(s) for {today}. Repayments: {warned} warned, {confirmed} auto-confirmed."))