import pytest
from impl import round_amount


def test_basic_rounding():
    assert round_amount(1.234) == 1.23
    assert round_amount(1.235) == 1.24
    assert round_amount(1.236) == 1.24


def test_negative_amount():
    assert round_amount(-1.234) == -1.23
    assert round_amount(-1.235) == -1.24


def test_zero():
    assert round_amount(0) == 0.0
    assert round_amount(0.0) == 0.0


def test_different_decimals():
    assert round_amount(1.2345, 3) == 1.234
    assert round_amount(1.2345, 1) == 1.2
