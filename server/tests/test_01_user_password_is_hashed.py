"""
User story: As a new Payback user, I want my password stored safely so that nobody who
sees the database can read it.

The test creates "fr@fr.com" with the password "payback-123" through create_user.

The saved password must NOT equal "payback-123" (it must be a hash), and check_password
must still recognize "payback-123" as correct.
"""

from django.test import TestCase

from user_app.models import AppUser


def make_user(email="fr@fr.com", tag="fr", password="payback-123"):
    """Creates a user the same way the app will: through UserManager.create_user."""
    return AppUser.objects.create_user(email, password, tag=tag, display_name=tag.title())


class Test_user_password_is_hashed(TestCase):
    def test_001_user_password_is_hashed(self):
        user = make_user()
        with self.subTest():
            self.assertNotEqual(user.password, "payback-123")
        self.assertTrue(user.check_password("payback-123"))
