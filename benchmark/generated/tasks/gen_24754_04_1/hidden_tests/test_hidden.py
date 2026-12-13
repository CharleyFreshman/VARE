import pytest
from impl import calculate_cursor, get_page_range

def test_exact_page_boundary():
    assert calculate_cursor(5, 5, 20) == 20

def test_last_page_exact():
    assert calculate_cursor(4, 10, 40) == 30
    assert calculate_cursor(5, 10, 40) == 40

def test_page_exceeds_total():
    assert calculate_cursor(10, 10, 50) == 50
    assert calculate_cursor(100, 10, 50) == 50

def test_single_item_pages():
    assert calculate_cursor(1, 1, 5) == 0
    assert calculate_cursor(3, 1, 5) == 2
    assert calculate_cursor(5, 1, 5) == 4
    assert calculate_cursor(6, 1, 5) == 5

def test_get_page_range_boundaries():
    assert get_page_range(0, 3, 7) == (0, 3)
    assert get_page_range(3, 3, 7) == (3, 6)
    assert get_page_range(6, 3, 7) == (6, 7)

def test_zero_total():
    assert calculate_cursor(1, 10, 0) == 0
    assert get_page_range(0, 10, 0) == (0, 0)