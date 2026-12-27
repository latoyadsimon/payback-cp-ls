"""
Day 5: the demo account. reset_demo() wipes everything that belongs to the demo users and
builds it again, so the demo always looks like an account that has lent and borrowed for
a couple of months: every status, a dispute, a repayment to confirm, history and alerts.

Run it with `python manage.py seed_demo` (cron does it every night on EC2).
Real users are never touched: everything here is filtered by is_demo=True.
"""

from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from user_app.models import AppUser, Block

from .models import Debt, DebtEvent, Notification, Repayment

from .exchange import rates_snapshot

DEMO_TAG = "demo"

# tag: (display name, home currency). The first one is the account visitors use.
PEOPLE = {
    DEMO_TAG: ("Alex", "USD"),
    "demo_maya": ("Maya", "USD"),
    "demo_jordan": ("Jordan", "USD"),
    "demo_priya": ("Priya", "EUR"),
    "demo_sam": ("Sam", "USD"),
    "demo_riley": ("Riley", "USD"),
}


def _people():
    """Creates the demo users the first time; afterwards only resets their profiles."""
    people = {}
    for tag, (name, currency) in PEOPLE.items():
        user, _ = AppUser.objects.get_or_create(
            tag=tag, defaults={"email": f"{tag}@demo.payback.invalid", "display_name": name, "is_demo": True}
        )
        user.display_name, user.home_currency, user.is_demo, user.reminders_enabled = name, currency, True, True
        user.set_unusable_password()  # nobody logs in with a password: only the "Try the demo" button
        user.save()
        people[tag] = user
    return people


class Builder:
    """Small helpers that create rows and then move their timestamps into the past."""

    def __init__(self, today):
        self.today = today

    def at(self, days_ago, hour=12):
        day = self.today - timedelta(days=days_ago)
        return timezone.make_aware(datetime.combine(day, time(hour)))

    def debt(self, lender, borrower, created_by, amount, reason, days_ago, due_in, currency="USD"):
        debt = Debt.objects.create(
            lender=lender, borrower=borrower, created_by=created_by, amount=Decimal(amount), currency=currency,
            reason=reason, due_date=self.today + timedelta(days=due_in),
        )
        Debt.objects.filter(id=debt.id).update(created_at=self.at(days_ago, 10))
        self.event(debt, created_by, f"{created_by.display_name} recorded {amount} {currency} for \"{reason}\".", days_ago, 10)
        return debt

    def respond(self, debt, status, days_ago, note=""):
        other = debt.borrower if debt.created_by_id == debt.lender_id else debt.lender
        debt.status = status
        if status == Debt.Status.CONFIRMED:
            debt.confirmed_at = self.at(days_ago, 18)
            debt.accepted_rates = rates_snapshot(debt)  # Day 5
        debt.dispute_note = note
        debt.save()
        words = {"confirmed": "accepted it.", "declined": "declined it.", "disputed": f"disputed it: \"{note}\""}
        self.event(debt, other, f"{other.display_name} {words[status]}", days_ago, 18)

    def repayment(self, debt, recorded_by, amount, days_ago, status, note="", dispute_note="", confirmed_days_ago=None):
        repayment = Repayment.objects.create(
            debt=debt, recorded_by=recorded_by, amount=Decimal(amount), paid_on=self.today - timedelta(days=days_ago),
            note=note, status=status, dispute_note=dispute_note, submitted_at=self.at(days_ago, 9),
        )
        Repayment.objects.filter(id=repayment.id).update(created_at=self.at(days_ago, 9))
        other = repayment.other_person
        money = f"{amount} {debt.currency}"
        self.event(debt, recorded_by, f"{recorded_by.display_name} recorded a repayment of {money}.", days_ago, 9)
        if status == Repayment.Status.CONFIRMED:
            when = days_ago if confirmed_days_ago is None else confirmed_days_ago
            Repayment.objects.filter(id=repayment.id).update(confirmed_at=self.at(when, 20))
            self.event(debt, other, f"{other.display_name} confirmed the {money} repayment.", when, 20)
            debt.refresh_paid_status()
        elif status == Repayment.Status.DISPUTED:
            self.event(debt, other, f"{other.display_name} disputed the {money} repayment: \"{dispute_note}\"", days_ago, 21)
        return repayment

    def event(self, debt, actor, message, days_ago, hour):
        event = DebtEvent.objects.create(debt=debt, actor=actor, message=message)
        DebtEvent.objects.filter(id=event.id).update(created_at=self.at(days_ago, hour))

    def alert(self, user, debt, kind, message, days_ago, read=False):
        note = Notification.objects.create(user=user, debt=debt, kind=kind, message=message, is_read=read)
        Notification.objects.filter(id=note.id).update(created_at=self.at(days_ago, 21))


@transaction.atomic
def reset_demo(today=None):
    """Wipes and rebuilds the demo data. Returns the demo user (Alex)."""
    p = _people()
    demo_users = AppUser.objects.filter(is_demo=True)
    # Deleting a debt also deletes its repayments, history and notifications (CASCADE).
    Debt.objects.filter(Q(lender__in=demo_users) | Q(borrower__in=demo_users)).delete()
    Notification.objects.filter(user__in=demo_users).delete()
    Block.objects.filter(Q(blocker__in=demo_users) | Q(blocked__in=demo_users)).delete()

    b = Builder(today or timezone.localdate())
    alex, maya, jordan, priya, sam, riley = (p[t] for t in PEOPLE)
    S, R, K = Debt.Status, Repayment.Status, Notification.Kind

    # 1) Alex lent Maya $120: one repayment confirmed, one waiting for Alex to confirm.
    tickets = b.debt(alex, maya, alex, "120.00", "Concert tickets", 40, due_in=10)
    b.respond(tickets, S.CONFIRMED, 39)
    b.repayment(tickets, maya, "40.00", 20, R.CONFIRMED, note="Zelle, ref 4821", confirmed_days_ago=19)
    b.repayment(tickets, maya, "30.00", 1, R.PENDING, note="Cash at lunch")
    b.alert(alex, tickets, K.TO_CONFIRM, "Maya recorded a repayment of 30.00 USD for \"Concert tickets\". "
            "Confirm it if you got it, or dispute it.", 1)

    # 2) Alex borrowed $45 from Jordan and paid it all back: PAID.
    groceries = b.debt(jordan, alex, jordan, "45.00", "Groceries", 60, due_in=-30)
    b.respond(groceries, S.CONFIRMED, 59)
    b.repayment(groceries, alex, "45.00", 35, R.CONFIRMED, note="Venmo", confirmed_days_ago=34)
    b.alert(alex, groceries, K.CONFIRMED, "Jordan confirmed your repayment of 45.00 USD.", 34, read=True)

    # 3) Alex borrowed $200 from Maya for rent: half paid back.
    rent = b.debt(maya, alex, alex, "200.00", "Rent share", 50, due_in=20)
    b.respond(rent, S.CONFIRMED, 49)
    b.repayment(rent, alex, "100.00", 25, R.CONFIRMED, note="Bank transfer", confirmed_days_ago=24)

    # 4) Priya owes Alex 50 EUR and is overdue: Alex can send a reminder.
    festival = b.debt(alex, priya, alex, "50.00", "Festival ticket", 30, due_in=-5, currency="EUR")
    b.respond(festival, S.CONFIRMED, 29)

    # 5) Alex borrowed $25 from Sam; Sam disputed Alex's repayment, so Alex has to fix it.
    cab = b.debt(sam, alex, sam, "25.00", "Cab home", 15, due_in=5)
    b.respond(cab, S.CONFIRMED, 14)
    b.repayment(cab, alex, "25.00", 3, R.DISPUTED, note="Cash", dispute_note="I only got $20 in cash")
    b.alert(alex, cab, K.DISPUTED, "Sam disputed your repayment of 25.00 USD: \"I only got $20 in cash\". "
            "Fix it or withdraw it.", 3)

    # 6) Riley disputed a debt Alex recorded: Alex can fix it or cancel it.
    phone = b.debt(alex, riley, alex, "80.00", "Phone screen repair", 10, due_in=21)
    b.respond(phone, S.DISPUTED, 9, note="It was $70, not $80")
    b.alert(alex, phone, K.DISPUTED, "Riley disputed \"Phone screen repair\": \"It was $70, not $80\". "
            "Fix it or cancel it.", 9, read=True)

    # 7) Jordan asked Alex to accept a new debt: "Waiting on you".
    dinner = b.debt(jordan, alex, jordan, "60.00", "Birthday dinner", 1, due_in=14)
    b.alert(alex, dinner, K.REQUEST, "Jordan recorded 60.00 USD for \"Birthday dinner\". Please review it.", 1)

    # 8) Alex asked Priya to accept $15: waiting for Priya.
    b.debt(alex, priya, alex, "15.00", "Coffee run", 2, due_in=7)

    # 9) Jordan declined one of Alex's requests.
    snacks = b.debt(alex, jordan, alex, "10.00", "Movie snacks", 6, due_in=3)
    b.respond(snacks, S.DECLINED, 5)

    # Alex paused Riley, so the Blocked users page has an example.
    Block.objects.create(blocker=alex, blocked=riley, level=Block.Level.PAUSE, reason="Sorting out the phone repair first")
    return alex