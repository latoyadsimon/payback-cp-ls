from datetime import timedelta
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status as s
from rest_framework.response import Response

from user_app.views import AuthenticatedView

from .exchange import ExchangeRateError, convert
from .history import log
from .models import Debt, Notification, Repayment
from .notify import money, notify
from .serializers import DebtSerializer, NotificationSerializer, RepaymentSerializer

from .exchange import ExchangeRateError, convert, rates_snapshot


def my_debts(user):
    """Every debt where this user is the lender OR the borrower. Nobody else's."""
    return (
        Debt.objects.filter(Q(lender=user) | Q(borrower=user))
        .select_related("lender", "borrower", "created_by")
        .prefetch_related("repayments__recorded_by", "events__actor")
    )


def forbidden(message):
    return Response({"detail": message}, status=s.HTTP_403_FORBIDDEN)


def bad_request(errors):
    return Response(errors, status=s.HTTP_400_BAD_REQUEST)


def dispute_note_from(request):
    """Day 4: a dispute must say why, so the other person knows what to fix."""
    note = str(request.data.get("dispute_note", "")).strip()
    if not note:
        return None, bad_request({"dispute_note": ["Say what's wrong, so the other person can fix it."]})
    if len(note) > 200:
        return None, bad_request({"dispute_note": ["Keep it under 200 characters."]})
    return note, None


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
        log(debt, request.user, f"{request.user.display_name} recorded {money(debt, debt.amount)} for \"{debt.reason}\".")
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
        me = request.user
        i_created_it = debt.created_by_id == me.id

        # ---- 1) Responding: {"status": "confirmed" | "declined" | "disputed"} ----
        if "status" in request.data:
            new_status = request.data["status"]
            if new_status not in self.RESPONSES:
                return bad_request({"status": [f"Choose one of: {', '.join(self.RESPONSES)}."]})
            if i_created_it:
                return forbidden("The other person has to respond to a debt you recorded.")
            # Day 4: a disputed debt can still be accepted later ("I checked, you're right").
            can_respond = debt.status == Debt.Status.PENDING or (
                debt.status == Debt.Status.DISPUTED and new_status == Debt.Status.CONFIRMED
            )
            if not can_respond:
                return bad_request({"status": [f"This debt is already {debt.status}."]})
            if new_status == Debt.Status.DISPUTED:
                note, error = dispute_note_from(request)
                if error:
                    return error
                debt.dispute_note = note
                log(debt, me, f"{me.display_name} disputed it: \"{note}\"")
                notify(debt.created_by, debt, Notification.Kind.DISPUTED,
                       f"{me.display_name} disputed \"{debt.reason}\": \"{note}\". Fix it or cancel it.")
            else:
                verb = "accepted" if new_status == Debt.Status.CONFIRMED else "declined"
                log(debt, me, f"{me.display_name} {verb} it.")
                # Day 5: tell the person who recorded it what the answer was.
                kind = Notification.Kind.ACCEPTED if new_status == Debt.Status.CONFIRMED else Notification.Kind.DECLINED
                notify(debt.created_by, debt, kind,
                       f"{me.display_name} {verb} \"{debt.reason}\" ({money(debt, debt.amount)}).")
            debt.status = new_status
            if new_status == Debt.Status.CONFIRMED:
                debt.confirmed_at = timezone.now()
                debt.dispute_note = ""
                debt.accepted_rates = rates_snapshot(debt)  # Day 5: remember the rate on this day
            debt.save()
            return Response(DebtSerializer(debt, context={"request": request}).data, status=s.HTTP_200_OK)

        # ---- 2) Editing the details: only the creator, only while pending or disputed ----
        if not i_created_it:
            return forbidden("Only the person who recorded this debt can edit it.")
        if debt.status not in (Debt.Status.PENDING, Debt.Status.DISPUTED):
            return bad_request({"detail": "Only pending or disputed debts can be edited."})
        data = {k: v for k, v in request.data.items() if k in self.EDITABLE}
        ser = DebtSerializer(debt, data=data, partial=True, context={"request": request})
        ser.is_valid(raise_exception=True)
        was_disputed = debt.status == Debt.Status.DISPUTED
        # Day 4: fixing a disputed debt sends it back to the other person to review again.
        debt = ser.save(status=Debt.Status.PENDING, dispute_note="")
        log(debt, me, f"{me.display_name} changed it to {money(debt, debt.amount)}, due {debt.due_date}.")
        if was_disputed:
            other = debt.borrower if debt.lender_id == me.id else debt.lender
            notify(other, debt, Notification.Kind.FIXED,
                   f"{me.display_name} changed \"{debt.reason}\" after your dispute. Please review it again.")
        return Response(DebtSerializer(debt, context={"request": request}).data, status=s.HTTP_200_OK)

    def delete(self, request, id):
        debt = self.get_debt(request, id)
        if debt.created_by_id != request.user.id:
            return forbidden("Only the person who recorded this debt can cancel it.")
        if debt.status not in (Debt.Status.PENDING, Debt.Status.DECLINED, Debt.Status.DISPUTED):
            return Response(
                {"detail": "Confirmed debts can't be deleted. Payback keeps an honest record."},
                status=s.HTTP_400_BAD_REQUEST,
            )
        debt.delete()
        return Response(status=s.HTTP_204_NO_CONTENT)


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
                "needs_attention": needs_attention(me),
                "next_due": DebtSerializer(next_due, context={"request": request}).data if next_due else None,
            },
            status=s.HTTP_200_OK,
        )


def needs_attention(me):
    """
    Day 4: everything that is waiting for ME to act, for the Dashboard.
    (New debt requests are already listed under "Waiting on you".)
    """
    items = []
    for debt in my_debts(me).filter(status=Debt.Status.DISPUTED, created_by=me):
        items.append({"debt": debt.id, "kind": "fix_debt",
                      "text": f"\"{debt.reason}\" was disputed: \"{debt.dispute_note}\". Fix it or cancel it."})
    repayments = Repayment.objects.filter(Q(debt__lender=me) | Q(debt__borrower=me)).select_related(
        "debt", "recorded_by")
    for repayment in repayments.filter(status=Repayment.Status.PENDING).exclude(recorded_by=me):
        items.append({"debt": repayment.debt_id, "kind": "confirm_repayment",
                      "text": f"{repayment.recorded_by.display_name} recorded a repayment of "
                              f"{money(repayment.debt, repayment.amount)}. Did you get it?"})
    for repayment in repayments.filter(status=Repayment.Status.DISPUTED, recorded_by=me):
        items.append({"debt": repayment.debt_id, "kind": "fix_repayment",
                      "text": f"Your repayment of {money(repayment.debt, repayment.amount)} was disputed: "
                              f"\"{repayment.dispute_note}\". Fix it or withdraw it."})
    return items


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
        # Day 4: either person can record a repayment. It starts PENDING, and the OTHER
        # person confirms it. Nothing counts toward the balance until then.
        debt = get_object_or_404(my_debts(request.user), id=id)
        me = request.user
        ser = RepaymentSerializer(data=request.data, context={"request": request, "debt": debt})
        ser.is_valid(raise_exception=True)
        repayment = ser.save(debt=debt, recorded_by=me)
        other = repayment.other_person
        log(debt, me, f"{me.display_name} recorded a repayment of {money(debt, repayment.amount)}.")
        notify(other, debt, Notification.Kind.TO_CONFIRM,
               f"{me.display_name} recorded a repayment of {money(debt, repayment.amount)} for \"{debt.reason}\". "
               "Confirm it if you got it, or dispute it.")
        return Response(ser.data, status=s.HTTP_201_CREATED)


class ARepayment(AuthenticatedView):
    """GET, PATCH, DELETE /api/v1/repayments/<id>/"""

    RESPONSES = [Repayment.Status.CONFIRMED, Repayment.Status.DISPUTED]

    def get_repayment(self, request, id):
        mine = Repayment.objects.filter(Q(debt__lender=request.user) | Q(debt__borrower=request.user))
        return get_object_or_404(mine.select_related("debt", "recorded_by"), id=id)

    def get(self, request, id):
        return Response(RepaymentSerializer(self.get_repayment(request, id)).data, status=s.HTTP_200_OK)

    def patch(self, request, id):
        repayment = self.get_repayment(request, id)
        debt, me = repayment.debt, request.user
        i_recorded_it = repayment.recorded_by_id == me.id

        # ---- 1) The other person responds: {"status": "confirmed" | "disputed", "dispute_note": "..."} ----
        if "status" in request.data:
            new_status = request.data["status"]
            if new_status not in self.RESPONSES:
                return bad_request({"status": [f"Choose one of: {', '.join(self.RESPONSES)}."]})
            if i_recorded_it:
                return forbidden("The other person has to confirm a repayment you recorded.")
            # Pending: confirm or dispute. Disputed: you can still change your mind and confirm.
            can_respond = repayment.status == Repayment.Status.PENDING or (
                repayment.status == Repayment.Status.DISPUTED and new_status == Repayment.Status.CONFIRMED
            )
            if not can_respond:
                return bad_request({"status": [f"This repayment is already {repayment.status}."]})
            if new_status == Repayment.Status.DISPUTED:
                note, error = dispute_note_from(request)
                if error:
                    return error
                repayment.status, repayment.dispute_note = new_status, note
                repayment.save()
                log(debt, me, f"{me.display_name} disputed the {money(debt, repayment.amount)} repayment: \"{note}\"")
                notify(repayment.recorded_by, debt, Notification.Kind.DISPUTED,
                       f"{me.display_name} disputed your repayment of {money(debt, repayment.amount)}: \"{note}\". "
                       "Fix it or withdraw it.")
            else:
                confirm_repayment(repayment, me)
            return Response(RepaymentSerializer(repayment).data, status=s.HTTP_200_OK)

        # ---- 2) The recorder fixes it: only while pending or disputed ----
        if not i_recorded_it:
            return forbidden("Only the person who recorded this repayment can change it.")
        if repayment.status == Repayment.Status.CONFIRMED:
            return bad_request({"detail": "Confirmed repayments are locked. You both agreed to it."})
        was_disputed = repayment.status == Repayment.Status.DISPUTED
        data = {k: v for k, v in request.data.items() if k in ("amount", "paid_on", "note")}
        ser = RepaymentSerializer(repayment, data=data, partial=True, context={"request": request, "debt": debt})
        ser.is_valid(raise_exception=True)
        # A fixed repayment goes back to the other person, and their 7 days start again.
        repayment = ser.save(status=Repayment.Status.PENDING, dispute_note="", auto_confirm_warned=False,
                             submitted_at=timezone.now())
        log(debt, me, f"{me.display_name} changed the repayment to {money(debt, repayment.amount)}.")
        notify(repayment.other_person, debt, Notification.Kind.FIXED if was_disputed else Notification.Kind.TO_CONFIRM,
               f"{me.display_name} changed a repayment to {money(debt, repayment.amount)} for \"{debt.reason}\". "
               "Please review it again.")
        return Response(RepaymentSerializer(repayment).data, status=s.HTTP_200_OK)

    def delete(self, request, id):
        # Withdrawing: the recorder takes back a repayment that isn't confirmed yet.
        repayment = self.get_repayment(request, id)
        if repayment.recorded_by_id != request.user.id:
            return forbidden("Only the person who recorded this repayment can withdraw it.")
        if repayment.status == Repayment.Status.CONFIRMED:
            return bad_request({"detail": "Confirmed repayments are locked. You both agreed to it."})
        debt, amount = repayment.debt, repayment.amount
        repayment.delete()
        log(debt, request.user, f"{request.user.display_name} withdrew the {money(debt, amount)} repayment.")
        return Response(status=s.HTTP_204_NO_CONTENT)


def confirm_repayment(repayment, by_user=None):
    """
    Day 4: used by the Confirm button AND by the automatic confirmation after 7 days
    (by_user=None). The repayment now counts, and the debt may become PAID.
    """
    debt = repayment.debt
    repayment.status = Repayment.Status.CONFIRMED
    repayment.dispute_note = ""
    repayment.confirmed_at = timezone.now()
    repayment.save()
    debt.refresh_paid_status()
    if by_user is None:
        log(debt, None, f"Payback confirmed the {money(debt, repayment.amount)} repayment automatically after 7 days.")
        for person in (repayment.recorded_by, repayment.other_person):
            notify(person, debt, Notification.Kind.CONFIRMED,
                   f"The {money(debt, repayment.amount)} repayment for \"{debt.reason}\" was confirmed automatically "
                   "after 7 days with no answer.")
    else:
        log(debt, by_user, f"{by_user.display_name} confirmed the {money(debt, repayment.amount)} repayment.")
        notify(repayment.recorded_by, debt, Notification.Kind.CONFIRMED,
               f"{by_user.display_name} confirmed your repayment of {money(debt, repayment.amount)}.")