import pytest
from impl import calculate_cursor, get_page_items


def test_calculate_cursor_basic():
    assert calculate_cursor(1, 10) == 10
    assert calculate_cursor(2, 10) == 20


def test_get_page_items():
    items = list(range(100))
    assert get_page_items(items, 0, 10) == list(range(10))
    assert get_page_items(items, 1, 10) == list(range(10, 20))