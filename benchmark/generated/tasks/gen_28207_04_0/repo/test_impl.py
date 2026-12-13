import pytest
from impl import calculate_cursor, get_next_cursor


def test_calculate_cursor_normal():
    result = calculate_cursor(100, 1, 10)
    assert result == {'start': 0, 'end': 10, 'has_next': True}


def test_calculate_cursor_last_page():
    result = calculate_cursor(25, 3, 10)
    assert result == {'start': 20, 'end': 25, 'has_next': False}


def test_get_next_cursor_normal():
    current = {'start': 0, 'end': 10, 'has_next': True}
    result = get_next_cursor(100, current, 10)
    assert result == {'start': 10, 'end': 20, 'has_next': True}