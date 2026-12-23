from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status as s
from rest_framework.response import Response

from user_app.views import AuthenticatedView

from .exchange import ExchangeRateError, convert
from .models import Debt, Notification, Repayment
from .notify import money, notify
from .serializers import DebtSerializer, NotificationSerializer, RepaymentSerializer


def my_debts(user):
    """Every debt where this user is the lender OR the borrower. Nobody else's."""
    return (
        Debt.objects.filter(Q(lender=user) | Q(borrower=user))
        .select_related("lender", "borrower", "created_by")
        .prefetch_related("repayments__recorded_by")
    )


def forbidden(message):
    return Response({"detail": message}, status=s.HTTP_403_FORBIDDEN)


class AllDebts(AuthenticatedView):
    """GET /api/v1/debts/?role=owe|owed&status=pending   POST /api/v1/debts/"""

    def get(self, request):
        debts = my_debts(request.user)
        role = request.query_params.get("role")
        if role == "owe":
            debts = debts.filter(borrower=request.user)
        elif role == "owed":
            debts = debts.filter(lender=request.user)
        status_filter = request.query_params.get("status")
        if status_filter:
            debts = debts.filter(status=status_filter)
        ser = DebtSerializer(debts, many=True, context={"request": request})
        return Response(ser.data, status=s.HTTP_200_OK)

    def post(self, request):
        ser = DebtSerializer(data=request.data, context={"request": request})
        ser.is_valid(raise_exception=True)
        debt = ser.save()  # status starts as PENDING (the model's default)
        # Day 3: tell the other person there's something to review (in-app only).
        other = debt.borrower if debt.lender_id == request.user.id else debt.lender
        notify(other, debt, Notification.Kind.REQUEST,
               f"{request.user.display_name} recorded {money(debt, debt.amount)} for \"{debt.reason}\". Please review it.",
               email=False)
        return Response(DebtSerializer(debt, context={"request": request}).data, status=s.HTTP_201_CREATED)


class ADebt(AuthenticatedView):
    """GET, PATCH, DELETE /api/v1/debts/<id>/"""

    RESPONSES = [Debt.Status.CONFIRMED, Debt.Status.DECLINED, Debt.Status.DISPUTED]
    EDITABLE = {"amount", "currency", "reason", "due_date"}

    def get_debt(self, request, id):
        # Someone else's debt is a 404, exactly as if it did not exist.
        return get_object_or_404(my_debts(request.user), id=id)

    def get(self, request, id):
        debt = self.get_debt(request, id)
        return Response(DebtSerializer(debt, context={"request": request}).data, status=s.HTTP_200_OK)

    def patch(self, request, id):
        debt = self.get_debt(request, id)
        i_created_it = debt.created_by_id == request.user.id

        # ---- 1) Responding: {"status": "confirmed" | "declined" | "disputed"} ----
        if "status" in request.data:
            new_status = request.data["status"]
            if new_status not in self.RESPONSES:
                return Response({"status": [f"Choose one of: {', '.join(self.RESPONSES)}."]},
                                status=s.HTTP_400_BAD_REQUEST)
            if i_created_it:
                return forbidden("The other person has to respond to a debt you recorded.")
            if debt.status != Debt.Status.PENDING:
                return Response({"status": [f"This debt is already {debt.status}."]},
                                status=s.HTTP_400_BAD_REQUEST)
            debt.status = new_status
            if new_status == Debt.Status.CONFIRMED:
                debt.confirmed_at = timezone.now()
            debt.save()
            return Response(DebtSerializer(debt, context={"request": request}).data, status=s.HTTP_200_OK)

        # ---- 2) Editing the details: only the creator, only while pending ----
        if not i_created_it:
            return forbidden("Only the person who recorded this debt can edit it.")
        if debt.status != Debt.Status.PENDING:
            return Response({"detail": "Only pending debts can be edited."}, status=s.HTTP_400_BAD_REQUEST)
        data = {k: v for k, v in request.data.items() if k in self.EDITABLE}
        ser = DebtSerializer(debt, data=data, partial=True, context={"request": request})
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=s.HTTP_200_OK)

    def delete(self, request, id):
        debt = self.get_debt(request, id)
        if debt.created_by_id != request.user.id:
            return forbidden("Only the person who recorded this debt can cancel it.")
        if debt.status not in (Debt.Status.PENDING, Debt.Status.DECLINED):
            return Response(
                {"detail": "Confirmed debts can't be deleted. Payback keeps an honest record."},
                status=s.HTTP_400_BAD_REQUEST,
            )
        debt.delete()
        return Response(status=s.HTTP_204_NO_CONTENT)






# converts every debt into your home currency:
class DebtSummary(AuthenticatedView):
    """GET /api/v1/debts/summary/  ->  the numbers on the Dashboard, in the user's home currency."""

    def get(self, request):
        me = request.user
        home = me.home_currency
        confirmed = my_debts(me).filter(status=Debt.Status.CONFIRMED)
        you_owe = owed_to_you = Decimal("0.00")
        rates_ok = True
        for debt in confirmed:
            try:
                # Day 3: External API #1 turns a 50 EUR debt into USD (or whatever "home" is).
                value = convert(debt.remaining, debt.currency, home)
            except ExchangeRateError:
                value, rates_ok = debt.remaining, False  # fall back to the raw number
            if debt.borrower_id == me.id:
                you_owe += value
            else:
                owed_to_you += value
        next_due = confirmed.order_by("due_date").first()
        return Response(
            {
                # Money goes out as text ("20.00"), the same way DRF's DecimalFields do.
                "home_currency": home,
                "you_owe": str(you_owe),
                "owed_to_you": str(owed_to_you),
                "rates_ok": rates_ok,
                "waiting_on_you": my_debts(me).filter(status=Debt.Status.PENDING).exclude(created_by=me).count(),
                "next_due": DebtSerializer(next_due, context={"request": request}).data if next_due else None,
            },
            status=s.HTTP_200_OK,
        )




class RemindBorrower(AuthenticatedView):
    """Day 3: POST /api/v1/debts/<id>/remind/  ->  the lender's "Send Reminder" button."""

    def post(self, request, id):
        debt = get_object_or_404(my_debts(request.user), id=id)
        if debt.lender_id != request.user.id:
            return forbidden("Only the lender can send a reminder.")
        if debt.status != Debt.Status.CONFIRMED:
            return Response({"detail": "Reminders are only for confirmed, unpaid debts."},
                            status=s.HTTP_400_BAD_REQUEST)
        now = timezone.now()
        if debt.last_reminded_at and now - debt.last_reminded_at < timedelta(days=1):
            return Response({"detail": "You already sent a reminder today. Try again tomorrow."},
                            status=s.HTTP_429_TOO_MANY_REQUESTS)
        note = notify(
            debt.borrower, debt, Notification.Kind.NUDGE,
            f"{request.user.display_name} sent a friendly reminder: {money(debt)} for \"{debt.reason}\" is due {debt.due_date}.",
        )
        debt.last_reminded_at = now
        debt.save(update_fields=["last_reminded_at"])
        return Response(NotificationSerializer(note).data, status=s.HTTP_201_CREATED)


class AllNotifications(AuthenticatedView):
    """Day 3: GET /api/v1/notifications/?unread=true"""

    def get(self, request):
        notes = request.user.notifications.all()
        if request.query_params.get("unread") == "true":
            notes = notes.filter(is_read=False)
        return Response(NotificationSerializer(notes, many=True).data, status=s.HTTP_200_OK)


class ReadAllNotifications(AuthenticatedView):
    """Day 3: POST /api/v1/notifications/read-all/"""

    def post(self, request):
        updated = request.user.notifications.filter(is_read=False).update(is_read=True)
        return Response({"updated": updated}, status=s.HTTP_200_OK)


class ANotification(AuthenticatedView):
    """Day 3: PATCH, DELETE /api/v1/notifications/<id>/  (only your own: others are 404)"""

    def patch(self, request, id):
        note = get_object_or_404(request.user.notifications, id=id)
        ser = NotificationSerializer(note, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=s.HTTP_200_OK)

    def delete(self, request, id):
        get_object_or_404(request.user.notifications, id=id).delete()
        return Response(status=s.HTTP_204_NO_CONTENT)


class ConvertCurrency(AuthenticatedView):
    """Day 3: GET /api/v1/rates/convert/?amount=35&from=USD&to=EUR  (the key stays on the server)"""

    def get(self, request):
        params = request.query_params
        try:
            amount = Decimal(params.get("amount", ""))
        except InvalidOperation:
            amount = None
        if amount is None or not amount.is_finite():  # "abc", "NaN" and "Infinity" are not amounts
            return Response({"amount": ["Enter a number."]}, status=s.HTTP_400_BAD_REQUEST)
        source = params.get("from", "").upper()
        target = params.get("to", request.user.home_currency).upper()
        if len(source) != 3 or len(target) != 3:
            return Response({"detail": "Use 3-letter currency codes like USD."}, status=s.HTTP_400_BAD_REQUEST)
        try:
            result = convert(amount, source, target)
        except ExchangeRateError as error:
            return Response({"detail": str(error)}, status=s.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"amount": str(amount), "from": source, "to": target, "result": str(result)},
                        status=s.HTTP_200_OK)



class ADebtRepayments(AuthenticatedView):
    """GET, POST /api/v1/debts/<id>/repayments/"""

    def get(self, request, id):
        debt = get_object_or_404(my_debts(request.user), id=id)
        ser = RepaymentSerializer(debt.repayments.all(), many=True)
        return Response(ser.data, status=s.HTTP_200_OK)

    def post(self, request, id):
        debt = get_object_or_404(my_debts(request.user), id=id)
        if debt.borrower_id != request.user.id:
            return forbidden("Only the borrower records repayments.")
        ser = RepaymentSerializer(data=request.data, context={"request": request, "debt": debt})
        ser.is_valid(raise_exception=True)
        ser.save(debt=debt, recorded_by=request.user)
        debt.refresh_paid_status()
        return Response(ser.data, status=s.HTTP_201_CREATED)


class ARepayment(AuthenticatedView):
    """GET, PATCH, DELETE /api/v1/repayments/<id>/"""

    def get_repayment(self, request, id):
        mine = Repayment.objects.filter(Q(debt__lender=request.user) | Q(debt__borrower=request.user))
        return get_object_or_404(mine, id=id)

    def get(self, request, id):
        return Response(RepaymentSerializer(self.get_repayment(request, id)).data, status=s.HTTP_200_OK)

    def patch(self, request, id):
        repayment = self.get_repayment(request, id)
        if repayment.recorded_by_id != request.user.id:
            return forbidden("Only the person who recorded this repayment can change it.")
        ser = RepaymentSerializer(repayment, data=request.data, partial=True,
                                  context={"request": request, "debt": repayment.debt})
        ser.is_valid(raise_exception=True)
        ser.save()
        repayment.debt.refresh_paid_status()
        return Response(ser.data, status=s.HTTP_200_OK)

    def delete(self, request, id):
        repayment = self.get_repayment(request, id)
        if repayment.recorded_by_id != request.user.id:
            return forbidden("Only the person who recorded this repayment can remove it.")
        debt = repayment.debt
        repayment.delete()
        debt.refresh_paid_status()
        return Response(status=s.HTTP_204_NO_CONTENT)