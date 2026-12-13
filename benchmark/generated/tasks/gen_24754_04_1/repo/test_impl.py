import pytest
from impl import calculate_cursor, get_page_range

def test_basic_calculation():
    assert calculate_cursor(1, 10, 100) == 0
    assert calculate_cursor(2, 10, 100) == 10
    assert calculate_cursor(3, 10, 100) == 20

def test_page_size_variations():
    assert calculate_cursor(1, 5, 50) == 0
    assert calculate_cursor(4, 5, 50) == 15

def test_get_page_range():
    assert get_page_range(0, 10, 100) == (0, 10)
    assert get_page_range(10, 10, 100) == (10, 20)

def test_invalid_inputs():
    assert calculate_cursor(0, 10, 100) == 0
    assert calculate_cursor(-1, 10, 100) == 0
    assert calculate_cursor(1, 0, 100) == 0
    assert calculate_cursor(1, -5, 100) == 0