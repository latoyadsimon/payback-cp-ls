"""
User story: As a user, I want one clear pause-or-block setting per person so that changing
my mind means updating it, not stacking duplicates.

The test creates "ash" and "brock", saves a Block where Ash pauses Brock, then tries to save
a second Block for the same pair.

PostgreSQL must refuse the second row with an IntegrityError, because of the
unique_block_pair UniqueConstraint.
"""

from django.db import IntegrityError
from django.test import TestCase

from user_app.models import AppUser, Block


def make_user(email="fr@fr.com", tag="fr", password="payback-123"):
    """Creates a user the same way the app will: through UserManager.create_user."""
    return AppUser.objects.create_user(email, password, tag=tag, display_name=tag.title())


class Test_block_only_once_per_person(TestCase):
    def test_010_block_only_once_per_person(self):
        ash = make_user("ash@fr.com", "ash")
        brock = make_user("brock@fr.com", "brock")
        Block.objects.create(blocker=ash, blocked=brock)
        with self.assertRaises(IntegrityError):
            Block.objects.create(blocker=ash, blocked=brock, level=Block.Level.BLOCK)
