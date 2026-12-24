"""
User story: As the app, I want a refresh without a refresh cookie to be refused so that the
React app knows to send the user to the login page.

The test sends a POST request to "refresh" with no cookies.

The endpoint must respond with a status code of 401.
"""

from django.urls import reverse
from rest_framework.test import APITestCase


class Test_refresh_fail_no_cookie(APITestCase):
    def test_023_refresh_fail_no_cookie(self):
        self.assertEqual(self.client.post(reverse("refresh")).status_code, 401)
