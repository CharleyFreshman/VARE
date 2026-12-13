import pytest
from impl import round_amount


def test_very_small_values():
    assert round_amount(0.005) == 0.01
    assert round_amount(0.004) == 0.0
    assert round_amount(0.0005, 3) == 0.001


def test_edge_cases():
    assert round_amount(1.005) == 1.01
    assert round_amount(2.555) == 2.56
    assert round_amount(-0.005) == -0.01


def test_large_numbers():
    assert round_amount(1234567.895, 2) == 1234567.90
    assert round_amount(9999999.999, 2) == 10000000.00
