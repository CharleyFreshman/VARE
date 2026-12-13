import pytest
from impl import calculate_total


def test_basic_sum():
    result = calculate_total([10.0, 20.0, 30.0])
    assert result == 60.0


def test_small_amounts():
    result = calculate_total([0.1, 0.2, 0.3])
    assert result == 0.6


def test_mixed_values():
    result = calculate_total([1.005, 2.005])
    assert result == 3.01
