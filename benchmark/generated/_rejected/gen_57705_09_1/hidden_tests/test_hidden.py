import pytest
from impl import calculate_total

def test_hidden_rounding_edge_case():
    result = calculate_total([0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005, 0.005])
    expected = 0.05
    assert result == expected, f'Expected {expected}, got {result}'

def test_hidden_large_amounts():
    result = calculate_total([1000.005, 2000.005, 3000.005])
    expected = 6000.02
    assert result == expected, f'Expected {expected}, got {result}'

def test_hidden_single_value():
    result = calculate_total([5.555])
    expected = 5.56
    assert result == expected, f'Expected {expected}, got {result}'
