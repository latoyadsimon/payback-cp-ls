from datetime import date, datetime, time
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import F, Q, Sum
from django.utils import timezone

# settings.AUTH_USER_MODEL is the string "user_app.AppUser".
# Using it (instead of importing AppUser) is Django's recommended way to
# point at the user model from another app.
User = settings.AUTH_USER_MODEL

MIN_AMOUNT = [MinValueValidator(Decimal("0.01"))]


class Debt(models.Model):
    """
    One informal loan between two people.
    A debt is PENDING until the other person accepts it.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        DECLINED = "declined", "Declined"
        DISPUTED = "disputed", "Disputed"
        PAID = "paid", "Paid"

    lender = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="debts_lent"
    )
    borrower = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="debts_owed"
    )
    # Whoever filled in the form. The OTHER person must accept it.
    created_by = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="debts_created"
    )

    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=MIN_AMOUNT)
    currency = models.CharField(max_length=3, default="USD")
    reason = models.CharField(max_length=120)
    due_date = models.DateField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)  # used by the honesty rating
    last_reminded_at = models.DateTimeField(null=True, blank=True)  # Day 3: lender's "Send Reminder" button
    dispute_note = models.CharField(max_length=200, blank=True)  # Day 4: why the other person disputed it
    # Day 5: the exchange rates on the day it was accepted, from `currency` to each person's
    # home currency, e.g. {"USD": "1.082100"}. Only for showing; the debt stays in `currency`.
    accepted_rates = models.JSONField(default=dict, blank=True)
    
    
    
    
    class Meta:
        ordering = ["due_date"]
        constraints = [
            models.CheckConstraint(
                condition=~Q(lender=F("borrower")), name="lender_is_not_borrower"
            ),
            models.CheckConstraint(
                condition=Q(amount__gt=0), name="debt_amount_positive"
            ),
        ]

    def __str__(self):
        return f"{self.borrower} owes {self.lender} {self.amount} {self.currency} ({self.status})"

    # ---- calculated values (not stored, computed from repayments) ----
    # Day 4: only repayments BOTH people agreed to count toward the balance.
    @property
    def total_repaid(self):
        total = self.repayments.filter(status=Repayment.Status.CONFIRMED).aggregate(total=Sum("amount"))["total"]
        return total or Decimal("0.00")

    @property
    def total_pending(self):
        """Repayments recorded but not confirmed yet: shown, but not counted."""
        total = self.repayments.filter(status=Repayment.Status.PENDING).aggregate(total=Sum("amount"))["total"]
        return total or Decimal("0.00")

    @property
    def remaining(self):
        return self.amount - self.total_repaid

    @property
    def is_overdue(self):
        return self.status == self.Status.CONFIRMED and self.due_date < date.today()

    # ---- validation that involves more than one field ----
    
    
    def refresh_paid_status(self):
        """Day 2: call after any repayment changes. Moves the debt to PAID at $0, and back if reopened."""
        if self.status == self.Status.CONFIRMED and self.remaining <= 0:
            self.status = self.Status.PAID
            # Day 4: "paid" means the day the last payment was MADE, not the day the lender
            # got around to confirming it, so a slow lender can't make a borrower look late.
            last_paid_on = self.repayments.filter(status=Repayment.Status.CONFIRMED).latest("paid_on").paid_on
            self.paid_at = timezone.make_aware(datetime.combine(last_paid_on, time(12)))
            self.save()
        elif self.status == self.Status.PAID and self.remaining > 0:
            self.status = self.Status.CONFIRMED
            self.paid_at = None
            self.save()   
    
    
    def clean(self):
        if self.created_by_id not in (self.lender_id, self.borrower_id):
            raise ValidationError("The creator must be the lender or the borrower.")


class Repayment(models.Model):
    """
    A record that some money was paid back.
    Recording a repayment does NOT move money. Payback only keeps the record.
    """

    class Method(models.TextChoices):
        MANUAL = "manual", "Recorded manually (cash, Zelle, Cash App...)"
        # Future version: IN_APP = "in_app", "Sent through Payback"

    class Status(models.TextChoices):  # Day 4: the other person has to agree
        PENDING = "pending", "Waiting for the other person"
        CONFIRMED = "confirmed", "Confirmed"
        DISPUTED = "disputed", "Disputed"

    debt = models.ForeignKey(Debt, on_delete=models.CASCADE, related_name="repayments")
    recorded_by = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="repayments_recorded"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=MIN_AMOUNT)
    method = models.CharField(
        max_length=10, choices=Method.choices, default=Method.MANUAL
    )
    paid_on = models.DateField(default=date.today)
    note = models.CharField(max_length=200, blank=True)  # Day 4: the payment reference ("Zelle, ref 4821")
    created_at = models.DateTimeField(auto_now_add=True)
    # ---- Day 4: two-person confirmation ----
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    dispute_note = models.CharField(max_length=200, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(default=timezone.now)  # starts the 7-day clock (again after a fix)
    auto_confirm_warned = models.BooleanField(default=False)  # the day-5 warning was sent

    class Meta:
        ordering = ["-paid_on", "-created_at"]

    @property
    def other_person(self):
        """The person who did NOT record this repayment: they confirm or dispute it."""
        debt = self.debt
        return debt.borrower if self.recorded_by_id == debt.lender_id else debt.lender

    def __str__(self):
        return f"{self.amount} toward debt #{self.debt_id}"

    def clean(self):
        # PAID is allowed too, so a repayment on a paid-off debt can still be corrected.
        if self.debt.status not in (Debt.Status.CONFIRMED, Debt.Status.PAID):
            raise ValidationError("You can only record repayments on a confirmed debt.")
        # When editing, don't count this repayment's old amount against itself.
        # Day 4: pending repayments count here too, so two pending $35s can't both fit a $35 debt.
        already_paid = self.debt.repayments.exclude(pk=self.pk).exclude(
            status=self.Status.DISPUTED
        ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        if self.amount > self.debt.amount - already_paid:
            raise ValidationError(
                {"amount": f"That's more than the remaining balance of {self.debt.amount - already_paid}."}
            )
            
class Notification(models.Model):
    """
    Day 3: one message in a user's in-app inbox (the bell icon).
    Reminders always create one of these. An email is sent too when possible.
    """

    class Kind(models.TextChoices):
        REQUEST = "request", "New debt to review"
        DUE_SOON = "due_soon", "Due in 3 days"
        DUE_TODAY = "due_today", "Due today"
        OVERDUE = "overdue", "Overdue"
        NUDGE = "nudge", "Reminder from the lender"
        # Day 4: repayment confirmation and disputes
        TO_CONFIRM = "to_confirm", "Repayment to confirm"
        CONFIRMED = "confirmed", "Repayment confirmed"
        DISPUTED = "disputed", "Disputed"
        FIXED = "fixed", "Changed after a dispute"
        AUTO_SOON = "auto_soon", "Confirms automatically soon"
        # Day 5: the person who recorded a debt hears back either way
        ACCEPTED = "accepted", "Request accepted"
        DECLINED = "declined", "Request declined"



    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    debt = models.ForeignKey(Debt, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    emailed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.kind}] to {self.user}: {self.message}"
    
    
    
class DebtEvent(models.Model):
    """
    Day 4: the debt's history ("Ben recorded $35 · Ana disputed it · ..."). Rows are only
    ever added, never edited, so both people can see how a disagreement was settled.
    """

    debt = models.ForeignKey(Debt, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)  # empty = Payback itself
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"#{self.debt_id}: {self.message}"
    