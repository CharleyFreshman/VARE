import pytest
from impl import calculate_cursor, get_next_cursor


def test_calculate_cursor_page_exceeds_total():
    result = calculate_cursor(25, 5, 10)
    assert result is None


def test_calculate_cursor_exact_division():
    result = calculate_cursor(30, 3, 10)
    assert result == {'start': 20, 'end': 30, 'has_next': False}


def test_get_next_cursor_exact_division():
    current = {'start': 10, 'end': 20, 'has_next': True}
    result = get_next_cursor(30, current, 10)
    assert result == {'start': 20, 'end': 30, 'has_next': False}


def test_get_next_cursor_no_next():
    current = {'start': 20, 'end': 30, 'has_next': False}
    result = get_next_cursor(30, current, 10)
    assert result is None


def test_calculate_cursor_zero_page():
    result = calculate_cursor(100, 0, 10)
    assert result is None