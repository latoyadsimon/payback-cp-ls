"""
User story: As a real user, I don't want strangers in the shared demo account to send me debt
requests or reminders, so the demo and real users can't see each other.

Jordan registers. A visitor logs in to the demo. The demo searches for "jor" and tries to record
a debt with @jordan; Jordan searches for "demo".

Both searches must return an empty list, and the debt must fail with 400 and a "friend_tag"
error. The demo can still find its own demo friends ("demo_" returns 5 people).
"""

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase


def register(client, email="jordan@fr.com", tag="jordan", password="payback-123"):
    """Registers a user through the API. The client keeps the login cookies it gets back."""
    return client.post(
        reverse("register"),
        data={"email": email, "password": password, "tag": tag, "display_name": tag.title()},
        format="json",
    )


class Test_demo_and_real_users_never_meet(APITestCase):
    def test_078_demo_and_real_users_never_meet(self):
        jordan = APIClient()
        register(jordan)
        self.client.post(reverse("demo_login"))
        demo_search = self.client.get(reverse("search_users"), {"tag": "jor"})
        friends = self.client.get(reverse("search_users"), {"tag": "demo_"})
        debt = self.client.post(reverse("all_debts"), data={
            "friend_tag": "jordan", "i_am": "lender", "amount": "20.00", "currency": "USD",
            "reason": "Lunch", "due_date": "2030-01-01"}, format="json")
        real_search = jordan.get(reverse("search_users"), {"tag": "demo"})
        with self.subTest():
            self.assertEqual(demo_search.json(), [])
            self.assertEqual(real_search.json(), [])
            self.assertEqual(debt.status_code, 400)
            self.assertIn("friend_tag", debt.json())
        self.assertEqual(len(friends.json()), 5)
