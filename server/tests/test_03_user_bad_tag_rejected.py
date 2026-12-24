"""
User story: As a user, I want every @tag to follow one simple format so that friends can
type it and find me.

The test builds (but does not save) a user with the tag "Misty!", which has a capital letter
and a symbol, then runs full_clean().

full_clean() must raise a ValidationError whose error dictionary has a "tag" key.
"""

from django.core.exceptions import ValidationError
from django.test import TestCase

from user_app.models import AppUser


class Test_user_bad_tag_rejected(TestCase):
    def test_003_user_bad_tag_rejected(self):
        user = AppUser(email="misty@fr.com", tag="Misty!", display_name="Misty")
        user.set_password("payback-123")
        with self.assertRaises(ValidationError) as error:
            user.full_clean()
        self.assertIn("tag", error.exception.message_dict)
