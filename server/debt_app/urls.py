# from django.urls import path

# from .views import ADebt, ADebtRepayments, AllDebts, ARepayment, DebtSummary

# urlpatterns = [
#     path("debts/", AllDebts.as_view(), name="all_debts"),
#     path("debts/summary/", DebtSummary.as_view(), name="debt_summary"),
#     path("debts/<int:id>/", ADebt.as_view(), name="a_debt"),
#     path("debts/<int:id>/repayments/", ADebtRepayments.as_view(), name="debt_repayments"),
#     path("repayments/<int:id>/", ARepayment.as_view(), name="a_repayment"),
# ]


from django.urls import path

from .views import (
    ADebt, ADebtRepayments, AllDebts, AllNotifications, ANotification, ARepayment,
    ConvertCurrency, DebtSummary, ReadAllNotifications, RemindBorrower,
)

urlpatterns = [
    path("debts/", AllDebts.as_view(), name="all_debts"),
    path("debts/summary/", DebtSummary.as_view(), name="debt_summary"),
    path("debts/<int:id>/", ADebt.as_view(), name="a_debt"),
    path("debts/<int:id>/repayments/", ADebtRepayments.as_view(), name="debt_repayments"),
    path("debts/<int:id>/remind/", RemindBorrower.as_view(), name="remind_borrower"),
    path("repayments/<int:id>/", ARepayment.as_view(), name="a_repayment"),
    path("notifications/", AllNotifications.as_view(), name="all_notifications"),
    path("notifications/read-all/", ReadAllNotifications.as_view(), name="read_all_notifications"),
    path("notifications/<int:id>/", ANotification.as_view(), name="a_notification"),
    path("rates/convert/", ConvertCurrency.as_view(), name="convert_currency"),
]