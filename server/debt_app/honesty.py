from django.utils import timezone

from .models import Debt


def honesty_for(user):
    """
    Payback's honesty rating, calculated from the debts this user BORROWED.

    Only debts both people agreed to count (confirmed or paid). Disputed,
    declined and pending debts are left out, so nobody's score drops over a
    debt they never accepted.

    - paid on or before the due date  -> on time  (full credit)
    - paid after the due date         -> late     (half credit)
    - confirmed and past the due date -> overdue  (no credit)
    - confirmed and not yet due       -> doesn't count yet
    """
    today = timezone.localdate()  # today's date in Eastern time (settings.TIME_ZONE)
    on_time = late = overdue = 0

    for debt in Debt.objects.filter(
        borrower=user, status__in=[Debt.Status.CONFIRMED, Debt.Status.PAID]
    ):
        if debt.status == Debt.Status.PAID:
            # paid_at is stored in UTC; convert to Eastern before taking the date.
            if debt.paid_at and timezone.localtime(debt.paid_at).date() <= debt.due_date:
                on_time += 1
            else:
                late += 1
        elif debt.due_date < today:
            overdue += 1

    counted = on_time + late + overdue
    if counted == 0:
        return {"score": None, "label": "New", "on_time": 0, "late": 0, "overdue": 0}

    score = round(100 * (on_time + 0.5 * late) / counted)
    if score >= 90:
        label = "Reliable"
    elif score >= 70:
        label = "Mostly on time"
    else:
        label = "Often late"
    return {"score": score, "label": label, "on_time": on_time, "late": late, "overdue": overdue}