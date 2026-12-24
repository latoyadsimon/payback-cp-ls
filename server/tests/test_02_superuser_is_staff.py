"""
User story: As the person running Payback, I want my admin account to reach the Django
admin so that I can look at the data while I build.

The test creates "boss@fr.com" through create_superuser.

The account must have is_staff set to True and is_superuser set to True.
"""

from django.test import TestCase

from user_app.models import AppUser


class Test_superuser_is_staff(TestCase):
    def test_002_superuser_is_staff(self):
        boss = AppUser.objects.create_superuser("boss@fr.com", "payback-123", tag="boss", display_name="Boss")
        with self.subTest():
            self.assertTrue(boss.is_staff)
        self.assertTrue(boss.is_superuser)
