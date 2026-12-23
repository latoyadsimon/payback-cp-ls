"""
User story: As a developer without a Resend key yet, I want the app to keep working and just
skip the email.

With RESEND_API_KEY set to "", send_email must return False and never call requests.post.
"""

from unittest.mock import patch

from django.test import TestCase, override_settings

from debt_app.emails import send_email


@override_settings(RESEND_API_KEY="")
class Test_send_email_skips_without_key(TestCase):
    @patch("debt_app.emails.requests.post")
    def test_062_send_email_skips_without_key(self, mock_post):
        result = send_email("sam@fr.com", "Hi", "Body")
        with self.subTest():
            self.assertFalse(result)
        mock_post.assert_not_called()
