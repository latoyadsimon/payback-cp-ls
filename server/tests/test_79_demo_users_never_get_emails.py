"""
User story: As the app owner, I don't want Payback emailing the made-up demo addresses so that
my Resend account isn't used up or flagged.

A Resend key is set and send_email is replaced by a fake. The demo records a repayment on the
"Rent share" debt with Maya, which notifies her.

Maya must get an in-app notification, but send_email must never be called.
"""

from unittest.mock import patch

from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from debt_app.models import Debt


@override_settings(RESEND_API_KEY="re_test_key")
class Test_demo_users_never_get_emails(APITestCase):
    @patch("debt_app.notify.send_email")
    def test_079_demo_users_never_get_emails(self, fake_send_email):
        self.client.post(reverse("demo_login"))
        rent = Debt.objects.get(reason="Rent share")
        response = self.client.post(reverse("debt_repayments", args=[rent.id]), data={"amount": "10.00"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 201)
            self.assertTrue(rent.lender.notifications.filter(kind="to_confirm").exists())
        fake_send_email.assert_not_called()
