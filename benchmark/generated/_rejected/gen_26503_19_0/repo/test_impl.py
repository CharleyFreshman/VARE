import pytest
from impl import paginate

def test_normal_pagination():
    result, cursor = paginate(100, 10, 1)
    assert result == (0, 10)
    assert cursor == 2

def test_page_overflow():
    result, cursor = paginate(100, 10, 15)
    assert result == (0, 0)
    assert cursor is None

def test_zero_total():
    result, cursor = paginate(0, 10, 1)
    assert result == (0, 0)
    assert cursor is None