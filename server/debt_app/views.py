from decimal import Decimal

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status as s
from rest_framework.response import Response

from user_app.views import AuthenticatedView

from .models import Debt, Repayment
from .serializers import DebtSerializer, RepaymentSerializer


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


class DebtSummary(AuthenticatedView):
    """GET /api/v1/debts/summary/  ->  the numbers on the Dashboard."""

    def get(self, request):
        me = request.user
        confirmed = my_debts(me).filter(status=Debt.Status.CONFIRMED)
        i_owe = [d for d in confirmed if d.borrower_id == me.id]
        owed_to_me = [d for d in confirmed if d.lender_id == me.id]
        next_due = confirmed.order_by("due_date").first()
        return Response(
            {
                # Money goes out as text ("20.00"), the same way DRF's DecimalFields do.
                "you_owe": str(sum((d.remaining for d in i_owe), Decimal("0.00"))),
                "owed_to_you": str(sum((d.remaining for d in owed_to_me), Decimal("0.00"))),
                "waiting_on_you": my_debts(me).filter(status=Debt.Status.PENDING).exclude(created_by=me).count(),
                "next_due": DebtSerializer(next_due, context={"request": request}).data if next_due else None,
            },
            status=s.HTTP_200_OK,
        )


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