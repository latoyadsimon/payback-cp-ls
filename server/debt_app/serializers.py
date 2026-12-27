from datetime import date

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from debt_app.honesty import honesty_for
from user_app.models import AppUser, Block

from .models import Debt, DebtEvent, Notification, Repayment

from decimal import ROUND_HALF_UP, Decimal
from .exchange import ExchangeRateError, convert

def django_errors_to_drf(error):
    """Turns a model's clean() error into the same JSON shape DRF uses: {"field": ["message"]}."""
    if hasattr(error, "error_dict"):
        return serializers.ValidationError(error.message_dict)
    return serializers.ValidationError({"non_field_errors": error.messages})


class RepaymentSerializer(serializers.ModelSerializer):
    recorded_by = serializers.CharField(source="recorded_by.tag", read_only=True)

    class Meta:
        model = Repayment
        fields = ["id", "debt", "amount", "method", "paid_on", "note", "recorded_by", "created_at", "status", "dispute_note", "confirmed_at", "submitted_at"]
        # Day 4: status changes only through the confirm/dispute rules in the view.
        read_only_fields = ["debt", "method", "created_at", "status", "dispute_note", "confirmed_at", "submitted_at"]

    def validate_paid_on(self, value):
        if value > date.today():
            raise serializers.ValidationError("A repayment can't be dated in the future.")
        return value

    def validate(self, attrs):
        # Reuse the rules written in Repayment.clean() (confirmed debt, no overpaying).
        if self.instance is None:
            repayment = Repayment(debt=self.context["debt"], recorded_by=self.context["request"].user)
        else:
            repayment = self.instance
        for field, value in attrs.items():
            setattr(repayment, field, value)
        try:
            repayment.clean()
        except DjangoValidationError as error:
            raise django_errors_to_drf(error)
        return attrs



class DebtEventSerializer(serializers.ModelSerializer):
    """Day 4: one line of a debt's history."""

    actor = serializers.CharField(source="actor.tag", read_only=True, default=None)

    class Meta:
        model = DebtEvent
        fields = ["id", "actor", "message", "created_at"]




class DebtSerializer(serializers.ModelSerializer):
    # ---- read-only: shown in every response ----
    lender = serializers.CharField(source="lender.tag", read_only=True)
    borrower = serializers.CharField(source="borrower.tag", read_only=True)
    created_by = serializers.CharField(source="created_by.tag", read_only=True)
    my_role = serializers.SerializerMethodField()
    other_person = serializers.SerializerMethodField()
    total_repaid = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    remaining = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    repayments = RepaymentSerializer(many=True, read_only=True)
    total_pending = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)  # Day 4
    history = DebtEventSerializer(source="events", many=True, read_only=True)  # Day 4
    in_my_currency = serializers.SerializerMethodField()  # Day 5

    # ---- write-only: only used when CREATING a debt ----
    friend_tag = serializers.CharField(write_only=True, required=False)
    i_am = serializers.ChoiceField(choices=["lender", "borrower"], write_only=True, required=False)

    # class Meta:
    #     model = Debt
    #     fields = [
    #         "id", "lender", "borrower", "created_by", "my_role", "other_person",
    #         "amount", "currency", "reason", "due_date", "status",
    #         "total_repaid", "remaining", "is_overdue",
    #         "confirmed_at", "paid_at", "created_at", "repayments",
    #         "friend_tag", "i_am",
    #     ]
    #     read_only_fields = ["status", "confirmed_at", "paid_at", "created_at"]



    # class Meta:
    #     model = Debt
    #     fields = [
    #         "id", "lender", "borrower", "created_by", "my_role", "other_person",
    #         "amount", "currency", "reason", "due_date", "status",
    #         "total_repaid", "remaining", "is_overdue",
    #         "confirmed_at", "paid_at", "created_at", "last_reminded_at", "repayments",
    #         "friend_tag", "i_am",
    #     ]
    #     read_only_fields = ["status", "confirmed_at", "paid_at", "created_at", "last_reminded_at"]
    class Meta:
        model = Debt
        fields = [
            "id", "lender", "borrower", "created_by", "my_role", "other_person",
            "amount", "currency", "reason", "due_date", "status",
            "total_repaid", "remaining", "is_overdue", "confirmed_at", "paid_at", "created_at", "last_reminded_at", "repayments", "total_pending", "dispute_note", "history", "in_my_currency", "friend_tag", "i_am",
        ]
        read_only_fields = ["status", "confirmed_at", "paid_at", "created_at", "last_reminded_at", "dispute_note"]


    def _me(self):
        return self.context["request"].user

    def get_my_role(self, debt):
        return "lender" if debt.lender_id == self._me().id else "borrower"

    def get_other_person(self, debt):
        other = debt.borrower if debt.lender_id == self._me().id else debt.lender
        person = {"tag": other.tag, "display_name": other.display_name}
        # The honesty rating is shown only while a decision is open: a pending request.
        if debt.status == Debt.Status.PENDING:
            person["honesty"] = honesty_for(other)
        return person


    def get_in_my_currency(self, debt):
        """
        Day 5: the same numbers in MY home currency, at today's rate, for showing only.
        The debt itself never changes: it is always repaid in debt.currency.
        None when the debt is already in my currency.
        """
        home = self._me().home_currency
        if debt.currency == home:
            return None
        try:
            rate = convert(Decimal("1"), debt.currency, home, places="0.0001")
            values = {field: str(convert(getattr(debt, field), debt.currency, home))
                      for field in ("amount", "total_repaid", "remaining", "total_pending")}
        except ExchangeRateError:
            return {"currency": home, "available": False, **self._when_accepted(debt, home)}
        return {"currency": home, "available": True, "rate": str(rate), **values, **self._when_accepted(debt, home)}

    def _when_accepted(self, debt, home):
        """
        Day 5: the rate saved on the day the debt was accepted, and what the amount was worth
        then, so people can compare it with today: {"accepted_rate": "1.0821", "accepted_amount": "54.11"}.
        """
        saved = debt.accepted_rates.get(home)
        if not saved:
            return {"accepted_rate": None, "accepted_amount": None}
        rate = Decimal(saved)
        return {
            "accepted_rate": str(rate.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
            "accepted_amount": str((debt.amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        }



    def validate_currency(self, value):
        value = value.upper()
        if len(value) != 3 or not value.isalpha():
            raise serializers.ValidationError("Use a 3-letter currency code like USD or EUR.")
        return value

    def validate_due_date(self, value):
        if value < date.today():
            raise serializers.ValidationError("The due date can't be in the past.")
        return value

    def validate(self, attrs):
        if self.instance is not None:  # editing: friend_tag and i_am can't change
            attrs.pop("friend_tag", None)
            attrs.pop("i_am", None)
            return attrs

        me = self._me()
        errors = {}
        if not attrs.get("friend_tag"):
            errors["friend_tag"] = ["Who is this debt with? Give their @tag."]
        if not attrs.get("i_am"):
            errors["i_am"] = ['Say whether you are the "lender" or the "borrower".']
        if errors:
            raise serializers.ValidationError(errors)

        tag = attrs.pop("friend_tag").strip().lstrip("@").lower()
        # friend = AppUser.objects.filter(tag=tag, is_active=True).first()
        # Day 5: demo users can only record debts with other demo users (and real with real).
        friend = AppUser.objects.filter(tag=tag, is_active=True, is_demo=me.is_demo).first()
        if friend is None:
            raise serializers.ValidationError({"friend_tag": [f"No one has the tag @{tag}."]})
        if friend == me:
            raise serializers.ValidationError({"friend_tag": ["You can't record a debt with yourself."]})
        if Block.objects.filter(blocker=friend, blocked=me).exists():
            # Pause or block: either way, no NEW requests from you.
            raise serializers.ValidationError({"friend_tag": [f"@{tag} isn't accepting new debts from you."]})

        if attrs.pop("i_am") == "lender":
            attrs["lender"], attrs["borrower"] = me, friend
        else:
            attrs["lender"], attrs["borrower"] = friend, me
        attrs["created_by"] = me
        return attrs
    
    
    
    
class NotificationSerializer(serializers.ModelSerializer):
    """Day 3: one inbox message. Only is_read can be changed."""

    kind_label = serializers.CharField(source="get_kind_display", read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "debt", "kind", "kind_label", "message", "is_read", "emailed", "created_at"]
        read_only_fields = ["debt", "kind", "message", "emailed", "created_at"]