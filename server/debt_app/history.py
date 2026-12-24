"""
Day 4: the one place that writes a debt's history.
Every change both people should be able to look back on goes through log().
"""

from .models import DebtEvent


def log(debt, actor, message):
    """actor=None means Payback did it (for example, an automatic confirmation)."""
    return DebtEvent.objects.create(debt=debt, actor=actor, message=message)