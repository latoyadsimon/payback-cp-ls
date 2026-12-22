from django.urls import path

from .views import ADebt, ADebtRepayments, AllDebts, ARepayment, DebtSummary

urlpatterns = [
    path("debts/", AllDebts.as_view(), name="all_debts"),
    path("debts/summary/", DebtSummary.as_view(), name="debt_summary"),
    path("debts/<int:id>/", ADebt.as_view(), name="a_debt"),
    path("debts/<int:id>/repayments/", ADebtRepayments.as_view(), name="debt_repayments"),
    path("repayments/<int:id>/", ARepayment.as_view(), name="a_repayment"),
]