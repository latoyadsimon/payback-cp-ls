from datetime import date, timedelta
from decimal import Decimal

from debt_app.models import Debt, Repayment
from user_app.models import AppUser, Block

# ---- Create three people (create_user hashes the password) ----
jordan = AppUser.objects.create_user("jordan@payback.com", "payback-123", tag="jordan", display_name="Jordan")
sam = AppUser.objects.create_user("sam@payback.com", "payback-123", tag="sam", display_name="Sam")
riley = AppUser.objects.create_user("riley@payback.com", "payback-123", tag="riley", display_name="Riley")

# ---- Sam records that he borrowed $35 from Jordan: it starts PENDING ----
car = Debt.objects.create(
    lender=jordan, borrower=sam, created_by=sam,
    amount=Decimal("35.00"), reason="Car repair",
    due_date=date.today() + timedelta(days=3),
)
print(car)

# ---- Jordan accepts it, then Sam pays $15 back ----
car.status = Debt.Status.CONFIRMED
car.save()
Repayment.objects.create(debt=car, recorded_by=sam, amount=Decimal("15.00"))
print("Remaining:", car.remaining)

# ---- Riley lends Sam $50 for concert tickets (still pending) ----
Debt.objects.create(
    lender=riley, borrower=sam, created_by=riley,
    amount=Decimal("50.00"), reason="Concert tickets",
    due_date=date.today() + timedelta(days=14),
)

# ---- Jordan pauses Riley ----
Block.objects.create(blocker=jordan, blocked=riley, reason="Too many requests")

# ---- The queries your pages will use ----
print("Sam owes:", list(sam.debts_owed.all()))
print("Jordan is owed:", list(jordan.debts_lent.all()))
print("Car repair payments:", list(car.repayments.all()))
print("Pending:", list(Debt.objects.filter(status="pending")))
print("Jordan has paused:", list(jordan.blocks_made.all()))