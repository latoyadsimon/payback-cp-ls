# debt_app/emails.py (External API #2)
"""
External API #2: Resend (https://resend.com), for reminder emails.

On Resend's free plan, without a verified domain, the "onboarding@resend.dev"
sender can only deliver to the email address on YOUR Resend account. Payback
therefore always creates an in-app notification, and the email is a bonus.
"""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

RESEND_URL = "https://api.resend.com/emails"


def send_email(to, subject, text):
    """Sends one plain-text email. Returns True if Resend accepted it, False otherwise."""
    if not settings.RESEND_API_KEY:
        logger.info("RESEND_API_KEY not set; skipping email to %s", to)
        return False
    try:
        response = requests.post(
            RESEND_URL,
            headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
            json={"from": settings.RESEND_FROM, "to": [to], "subject": subject, "text": text},
            timeout=10,
        )
    except requests.RequestException as error:
        logger.warning("Resend request failed: %s", error)
        return False
    if response.status_code >= 400:
        # 403 here usually means: free plan, sending to someone other than you.
        logger.warning("Resend refused email to %s: %s %s", to, response.status_code, response.text)
        return False
    return True