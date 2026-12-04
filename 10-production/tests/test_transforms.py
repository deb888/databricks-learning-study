"""Unit tests for 04-etl-medallion/transforms.py (pure Python, no Spark)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "04-etl-medallion"))

from transforms import amount_band, compute_amount, is_valid_order, normalize_status


def test_normalize_status():
    assert normalize_status("Completed") == "completed"
    assert normalize_status("  REFUNDED ") == "refunded"
    assert normalize_status("cancelled") == "cancelled"
    assert normalize_status("weird") == "unknown"
    assert normalize_status(None) == "unknown"


def test_compute_amount():
    assert compute_amount(2, 49.99) == 99.98
    assert compute_amount(3, 19.99) == 59.97
    assert compute_amount(0, 10.0) == 0.0
    assert compute_amount(None, 10.0) is None
    assert compute_amount(2, None) is None


def test_is_valid_order():
    assert is_valid_order(2, 49.99, "completed") is True
    assert is_valid_order(0, 49.99, "completed") is False
    assert is_valid_order(2, -1.0, "completed") is False
    assert is_valid_order(2, 49.99, "bogus") is False
    assert is_valid_order(None, 49.99, "completed") is False


def test_amount_band():
    assert amount_band(10.0) == "small"
    assert amount_band(49.99) == "small"
    assert amount_band(50.0) == "medium"
    assert amount_band(149.99) == "medium"
    assert amount_band(150.0) == "large"
    assert amount_band(None) == "unknown"
