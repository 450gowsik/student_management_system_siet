"""
Small general-purpose helpers shared across modules.
"""


def clamp(value, low, high):
    """Restrict *value* to the range [low, high]."""
    return max(low, min(high, value))
