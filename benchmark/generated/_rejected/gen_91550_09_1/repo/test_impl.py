import pytest
from impl import calculate_total

def test_basic_rounding():
    result = calculate_total([1.005, 2.005, 3.005])
    assert result == 6.02

def test_single_price():
    result = calculate_total([5.555])
    assert result == 5.56

def test_zero_prices():
    result = calculate_total([])
    assert result == 0.0

def test_negative_prices():
    result = calculate_total([-1.5, 2.5])
    assert result == 1.0