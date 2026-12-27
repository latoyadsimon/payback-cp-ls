"""
User story: As a visitor, I don't want someone else to lock me out of the shared demo account,
so nobody can change its email or password.

A visitor logs in to the demo and sends PATCH requests to "me": one with a new password, one with
a new email, and one that only changes the display name (sending the same email back, as the
Settings page does).

The first two must respond with 400 and a "detail" message; the third must respond with 200.
"""

from django.urls import reverse
from rest_framework.test import APITestCase


class Test_demo_cannot_change_login(APITestCase):
    def test_080_demo_cannot_change_login(self):
        me = self.client.post(reverse("demo_login")).json()["user"]
        password = self.client.patch(reverse("me"), data={"password": "hacked-123"}, format="json")
        email = self.client.patch(reverse("me"), data={"email": "mine@fr.com"}, format="json")
        name = self.client.patch(reverse("me"), data={"display_name": "Alex B", "email": me["email"]}, format="json")
        with self.subTest():
            self.assertEqual(password.status_code, 400)
            self.assertEqual(email.status_code, 400)
            self.assertIn("detail", email.json())
        self.assertEqual(name.status_code, 200)
