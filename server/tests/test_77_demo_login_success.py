"""
User story: As a visitor, I want one "Try the demo" button so that I can look around without
making an account or knowing a password.

A client with no cookies sends a POST request to the endpoint named "demo_login".

The endpoint must respond with 200, return the user @demo with is_demo true, and set the
"access" and "refresh" cookies, so that a GET request to "me" then works.
"""

from django.urls import reverse
from rest_framework.test import APITestCase


class Test_demo_login_success(APITestCase):
    def test_077_demo_login_success(self):
        response = self.client.post(reverse("demo_login"))
        with self.subTest():
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["user"]["tag"], "demo")
            self.assertTrue(response.json()["user"]["is_demo"])
            self.assertIn("access", response.cookies)
            self.assertIn("refresh", response.cookies)
        self.assertEqual(self.client.get(reverse("me")).json()["tag"], "demo")
