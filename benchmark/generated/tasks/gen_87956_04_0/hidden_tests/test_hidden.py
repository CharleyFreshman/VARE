import pytest
from impl import paginate


def test_exact_fit_no_next_cursor():
    data = list(range(1, 7))  # 6 items, exactly 2 pages of 3
    page, cursor = paginate(data, 3, 2)
    assert page == [4, 5, 6]
    assert cursor is None


def test_single_page_exact_fit():
    data = list(range(1, 4))  # 3 items, exactly 1 page of 3
    page, cursor = paginate(data, 3, 1)
    assert page == [1, 2, 3]
    assert cursor is None


def test_empty_data():
    data = []
    page, cursor = paginate(data, 10, 1)
    assert page == []
    assert cursor is None


def test_page_size_one():
    data = [42]
    page, cursor = paginate(data, 1, 1)
    assert page == [42]
    assert cursor is None


def test_invalid_page_num_zero():
    data = [1, 2, 3]
    page, cursor = paginate(data, 2, 0)
    assert page == []
    assert cursor is None


def test_invalid_page_num_negative():
    data = [1, 2, 3]
    page, cursor = paginate(data, 2, -1)
    assert page == []
    assert cursor is None