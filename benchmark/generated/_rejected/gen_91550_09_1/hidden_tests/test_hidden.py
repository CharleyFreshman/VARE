import pytest
from impl import calculate_total

def test_multiple_small_values():
    result = calculate_total([0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005])
    assert result == 0.05

def test_large_amount():
    result = calculate_total([1234.567, 8765.432])
    assert result == 10000.0

def test_very_small_values():
    result = calculate_total([0.001, 0.002, 0.003, 0.004, 0.005])
    assert result == 0.01

def test_mixed_precision():
    result = calculate_total([1.004, 1.005, 1.006])
    assert result == 3.02

def test_rounding_edge_case():
    result = calculate_total([2.5])
    assert result == 2.5