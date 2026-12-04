"""Pure-Python row-level transform functions for the medallion ETL.

Kept free of PySpark so they can be unit-tested locally with pytest
(see 10-production/tests/test_transforms.py). Notebooks use them inside UDFs.
"""

VALID_STATUSES = {"completed", "refunded", "cancelled"}


def normalize_status(status):
    """Lowercase + strip; unknown values become 'unknown'."""
    if status is None:
        return "unknown"
    s = str(status).strip().lower()
    return s if s in VALID_STATUSES else "unknown"


def compute_amount(quantity, unit_price):
    """Line total, rounded to cents. Returns None if inputs are missing."""
    if quantity is None or unit_price is None:
        return None
    return round(float(quantity) * float(unit_price), 2)


def is_valid_order(quantity, unit_price, status):
    """A row is valid if quantity > 0, price >= 0, and status is known."""
    if quantity is None or unit_price is None:
        return False
    if float(quantity) <= 0 or float(unit_price) < 0:
        return False
    return normalize_status(status) in VALID_STATUSES


def amount_band(amount):
    """Small / medium / large bucket for reporting."""
    if amount is None:
        return "unknown"
    if amount < 50:
        return "small"
    if amount < 150:
        return "medium"
    return "large"
