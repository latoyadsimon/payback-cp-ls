"""
User story: As a borrower, I want reminder emails so that I see them even when I'm not in the
app.

requests.post is mocked to answer 200. send_email("sam@fr.com", "Hi", "Body") must return True,
call https://api.resend.com/emails, and send the key in an "Authorization: Bearer ..." header
(never in the URL).
"""

from unittest.mock import patch

from django.test import TestCase, override_settings

from debt_app.emails import RESEND_URL, send_email


@override_settings(RESEND_API_KEY="re_test_key")
class Test_send_email_calls_resend(TestCase):
    @patch("debt_app.emails.requests.post")
    def test_061_send_email_calls_resend(self, mock_post):
        mock_post.return_value.status_code = 200
        result = send_email("sam@fr.com", "Hi", "Body")
        with self.subTest():
            self.assertTrue(result)
            self.assertEqual(mock_post.call_args.args[0], RESEND_URL)
            self.assertEqual(mock_post.call_args.kwargs["headers"]["Authorization"], "Bearer re_test_key")
        self.assertEqual(mock_post.call_args.kwargs["json"]["to"], ["sam@fr.com"])
