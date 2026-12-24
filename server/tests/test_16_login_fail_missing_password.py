"""
User story: As a user, if I forget to type my password I want to be told so, instead of getting
a confusing error.

The test sends a POST request to "login" with only {"email": "jordan@fr.com"}.

The endpoint must respond with a status code of 400 and a body that has a "detail" key.
"""

from django.urls import reverse
from rest_framework.test import APITestCase


class Test_login_fail_missing_password(APITestCase):
    def test_016_login_fail_missing_password(self):
        response = self.client.post(reverse("login"), data={"email": "jordan@fr.com"}, format="json")
        with self.subTest():
            self.assertEqual(response.status_code, 400)
        self.assertIn("detail", response.json())
