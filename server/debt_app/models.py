from datetime import date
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
    @property
    def total_repaid(self):
        total = self.repayments.aggregate(total=Sum("amount"))["total"]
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
            self.paid_at = timezone.now()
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

    debt = models.ForeignKey(Debt, on_delete=models.CASCADE, related_name="repayments")
    recorded_by = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="repayments_recorded"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=MIN_AMOUNT)
    method = models.CharField(
        max_length=10, choices=Method.choices, default=Method.MANUAL
    )
    paid_on = models.DateField(default=date.today)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-paid_on", "-created_at"]

    def __str__(self):
        return f"{self.amount} toward debt #{self.debt_id}"

    def clean(self):
        # if self.debt.status not in (Debt.Status.CONFIRMED,):
        #     raise ValidationError("You can only record repayments on a confirmed debt.")
        # PAID is allowed too, so a repayment on a paid-off debt can still be corrected.
        if self.debt.status not in (Debt.Status.CONFIRMED, Debt.Status.PAID):
            raise ValidationError("You can only record repayments on a confirmed debt.")
        # When editing, don't count this repayment's old amount against itself.
        already_paid = self.debt.repayments.exclude(pk=self.pk).aggregate(
            total=Sum("amount")
        )["total"] or Decimal("0.00")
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