import pytest
from impl import calculate_total

def test_calculate_total():
    result = calculate_total([1.005, 2.005, 3.005])
    expected = 6.02
    assert result == expected, f'Expected {expected}, got {result}'

def test_calculate_total_simple():
    result = calculate_total([1.5, 2.5, 3.0])
    expected = 7.0
    assert result == expected, f'Expected {expected}, got {result}'
