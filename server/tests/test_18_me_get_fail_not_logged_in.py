"""
User story: As a user, I want my account details to stay private so that nobody who isn't logged
in as me can read them.

The test sends a GET request to "me" with no cookies at all.

The endpoint must respond with a status code of 401.
"""

from django.urls import reverse
from rest_framework.test import APITestCase


class Test_me_get_fail_not_logged_in(APITestCase):
    def test_018_me_get_fail_not_logged_in(self):
        response = self.client.get(reverse("me"))
        self.assertEqual(response.status_code, 401)
